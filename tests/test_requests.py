"""Send one real request to each running service. espeak-ng makes the samples.

    docker compose up -d --wait --wait-timeout 900
    WYOMING_SERVICES=stt,tts,wakeword \
        uv run --no-project --with pytest,pyyaml,wyoming pytest tests/test_requests.py
"""

import array
import asyncio
import json
import os
import subprocess
import sys
import time
import urllib.request
import wave

import pytest
from wyoming.asr import Transcribe, Transcript
from wyoming.audio import AudioChunk, AudioStart, AudioStop
from wyoming.client import AsyncTcpClient
from wyoming.error import Error
from wyoming.event import Event
from wyoming.info import Info
from wyoming.tts import Synthesize
from wyoming.wake import Detect, Detection, NotDetected

from services import ROOT, SERVICES, host_port

sys.path.insert(0, str(ROOT))

from healthcheck import describe  # noqa: E402

RUNNING = [name for name in os.environ.get("WYOMING_SERVICES", "").split(",") if name]
QUESTION = "what time is it in london"
MAX_WRONG_WORDS = 2  # of 6: the voice of espeak-ng is not clear for the small models
MIN_SECONDS = 1.0
MIN_PEAK = 1000  # of 32767

pytestmark = pytest.mark.skipif(not RUNNING, reason="WYOMING_SERVICES names no running service")


def running(server: str) -> list[str]:
    return [name for name in RUNNING if name in SERVICES and SERVICES[name]["build"]["args"]["SERVER"] == server]


async def request(port: int, events: list[Event], last: str) -> list[Event]:
    """Send the events, and return the answers up to the one of the type last."""
    answers = []
    async with AsyncTcpClient("127.0.0.1", port, connect_timeout=5, read_timeout=120) as client:
        for event in events:
            await client.write_event(event)
        while not answers or answers[-1].type != last:
            event = await client.read_event()
            assert event is not None, f"the server closed the connection after {answers}"
            assert not Error.is_type(event.type), event.data
            assert not NotDetected.is_type(event.type), "the wake word is not in the sample"
            answers.append(event)
    return answers


def sample(path, text: str, speed: int) -> list[Event]:
    """The audio events of a spoken text."""
    subprocess.run(["espeak-ng", "-v", "en-us", "-s", str(speed), "-w", str(path), text], check=True)
    with wave.open(str(path)) as wav:
        form = {"rate": wav.getframerate(), "width": wav.getsampwidth(), "channels": wav.getnchannels()}
        events = [AudioStart(**form).event()]
        while audio := wav.readframes(1024):
            events.append(AudioChunk(audio=audio, **form).event())
    return events + [AudioStop().event()]


def wrong_words(expected: str, actual: str) -> int:
    """The number of words to change, add or remove."""
    words = "".join(c for c in actual.lower() if c.isalnum() or c.isspace()).split()
    row = list(range(len(words) + 1))
    for i, word in enumerate(expected.split(), 1):
        previous, row[0] = row[0], i
        for j, other in enumerate(words, 1):
            previous, row[j] = row[j], min(row[j] + 1, row[j - 1] + 1, previous + (word != other))
    return row[-1]


def test_wrong_words():
    assert wrong_words(QUESTION, "What time is it in London?") == 0
    assert wrong_words(QUESTION, "what time is in london") == 1
    assert wrong_words(QUESTION, "") == 6


@pytest.mark.parametrize("name", [name for name in RUNNING if name in SERVICES])
def test_describe(name):
    info: Info = asyncio.run(describe("127.0.0.1", host_port(name)))
    server = SERVICES[name]["build"]["args"]["SERVER"]
    if server == "wakeword":
        assert "hey_mycroft" in [model.name for model in info.wake[0].models]
    else:
        program = (info.asr if server == "stt" else info.tts)[0]
        assert program.name == SERVICES[name]["command"][1]


@pytest.mark.parametrize("name", running("stt"))
def test_transcript(name, tmp_path):
    events = [Transcribe(language="en-US").event(), *sample(tmp_path / "question.wav", QUESTION, 140)]
    answers = asyncio.run(request(host_port(name), events, "transcript"))
    text = Transcript.from_event(answers[-1]).text
    print(f"{name}: {text!r}")
    assert wrong_words(QUESTION, text) <= MAX_WRONG_WORDS, text


@pytest.mark.parametrize("name", running("tts"))
def test_speech(name):
    events = [Synthesize(text="One, two, three, four, five.").event()]
    answers = asyncio.run(request(host_port(name), events, "audio-stop"))
    start = AudioStart.from_event(next(event for event in answers if AudioStart.is_type(event.type)))
    audio = b"".join(event.payload for event in answers if AudioChunk.is_type(event.type))
    seconds = len(audio) / (start.rate * start.width * start.channels)
    # 8-bit WAV audio has no sign, and 128 is silence.
    samples = array.array("h", audio) if start.width == 2 else [(value - 128) * 256 for value in audio]
    peak = max(abs(value) for value in samples)
    print(f"{name}: {seconds:.2f} s, peak {peak}, {start.rate} Hz, {start.width} bytes")
    assert seconds >= MIN_SECONDS
    assert peak >= MIN_PEAK


@pytest.mark.parametrize("name", running("wakeword"))
def test_detection(name, tmp_path):
    events = [Detect(names=["hey_mycroft"]).event(), *sample(tmp_path / "wake.wav", "hey mycroft", 130)]
    answers = asyncio.run(request(host_port(name), events, "detection"))
    assert Detection.from_event(answers[-1]).name == "hey_mycroft"


@pytest.mark.skipif("persona" not in RUNNING, reason="persona does not run")
def test_persona_api_answers():
    """The server starts to listen after it connects to a messagebus on port 8181."""
    end = time.monotonic() + 120
    while True:
        try:
            with urllib.request.urlopen("http://127.0.0.1:8337/ollama/api/tags", timeout=10) as answer:
                models = json.load(answer)["models"]
            break
        except OSError:
            if time.monotonic() > end:
                raise
            time.sleep(2)
    assert [model["name"] for model in models] == ["Open Voice OS"]
