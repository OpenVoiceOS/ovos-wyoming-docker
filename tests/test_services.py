"""Check the compose file, and ask each running server for its Info.

    uv pip install pytest pyyaml wyoming
    docker compose up -d --wait --wait-timeout 900
    WYOMING_SERVICES=stt,tts,wakeword pytest tests
"""

import asyncio
import json
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path

import pytest
import yaml
from wyoming.client import AsyncTcpClient
from wyoming.tts import Synthesize

ROOT = Path(__file__).parent.parent
sys.path.insert(0, str(ROOT))

from healthcheck import describe  # noqa: E402

COMPOSE_TEXT = (ROOT / "docker-compose.yml").read_text()
SERVICES = yaml.safe_load(COMPOSE_TEXT)["services"]
RUNNING = [name for name in os.environ.get("WYOMING_SERVICES", "").split(",") if name]


def host_port(service: str) -> int:
    variable, default = re.fullmatch(r"\$\{(\w+):-(\d+)\}:8080", SERVICES[service]["ports"][0]).groups()
    return int(os.environ.get(variable, default))


@pytest.mark.skipif(not shutil.which("docker"), reason="docker is not installed")
def test_compose_config_is_valid():
    subprocess.run(["docker", "compose", "--profile", "*", "config", "--quiet"], cwd=ROOT, check=True)


def test_env_example_has_the_defaults_of_the_compose_file():
    defaults = dict(re.findall(r"\$\{(\w+):-([^}]*)\}", COMPOSE_TEXT))
    lines = (ROOT / ".env.example").read_text().splitlines()
    assert dict(line.split("=", 1) for line in lines if line and line[0] != "#") == defaults


def test_ports_are_different():
    ports = [host_port(name) for name in SERVICES]
    assert len(set(ports)) == len(ports)


def test_each_service_has_a_volume_for_its_models():
    volumes = yaml.safe_load(COMPOSE_TEXT)["volumes"]
    for name, service in SERVICES.items():
        assert f"{name}-models:/models" in service["volumes"]
        assert f"{name}-models" in volumes


def test_the_wake_word_of_the_configuration_exists():
    config = json.loads((ROOT / "config" / "mycroft.conf").read_text())
    assert config["listener"]["wake_word"] in config["hotwords"]


@pytest.mark.skipif(not RUNNING, reason="WYOMING_SERVICES names no running service")
@pytest.mark.parametrize("name", RUNNING)
def test_server_answers_describe(name):
    info = asyncio.run(describe("127.0.0.1", host_port(name)))
    server = SERVICES[name]["build"]["args"]["SERVER"]
    if server == "wakeword":
        assert info.wake[0].models
    elif server == "stt":
        assert info.asr[0].name == SERVICES[name]["command"][1]
        assert info.asr[0].models[0].languages
    else:
        assert info.tts[0].name == SERVICES[name]["command"][1]
        assert info.tts[0].voices


async def speak(port: int) -> int:
    """The number of audio bytes for one sentence."""
    async with AsyncTcpClient("127.0.0.1", port, read_timeout=60) as client:
        await client.write_event(Synthesize(text="one two three").event())
        size = 0
        while (event := await client.read_event()) and event.type != "audio-stop":
            assert event.type != "error", event.data
            size += len(event.payload or b"")
        return size


@pytest.mark.parametrize("name", [n for n in RUNNING if SERVICES[n]["build"]["args"]["SERVER"] == "tts"])
def test_tts_speaks(name):
    assert asyncio.run(speak(host_port(name))) > 10000
