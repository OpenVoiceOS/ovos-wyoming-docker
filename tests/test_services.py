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
COMPOSE = yaml.safe_load(COMPOSE_TEXT)
# The service persona is not a Wyoming server, and has no ports.
SERVICES = {name: service for name, service in COMPOSE["services"].items() if "ports" in service}
MODELS_TEXT = (ROOT / "docs" / "models.md").read_text()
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
    for name, service in SERVICES.items():
        assert f"{name}-models:/models" in service["volumes"]
        assert f"{name}-models" in COMPOSE["volumes"]


def table_rows(heading: str) -> list[list[str]]:
    """The cells of the first table below a heading of docs/models.md."""
    section = MODELS_TEXT.split(f"\n## {heading}\n")[1].split("\n## ")[0]
    lines = [line for line in section.splitlines() if line.startswith("|")]
    return [[cell.strip(" `") for cell in line.strip("|").split("|")] for line in lines[2:]]


def test_each_older_image_has_a_service():
    rows = table_rows("The older images")
    assert {row[1] for row in rows} <= set(COMPOSE["services"])
    images = [row[0] for row in rows + table_rows("Images without a service")]
    assert len(images) == len(set(images)) == 53


def test_only_the_services_with_models_have_values_in_the_table():
    with_values = {row[1] for row in table_rows("The older images") if row[2] or row[3]}
    assert with_values == {row[0] for row in table_rows("Select a model")}


def test_the_section_of_the_configuration_is_the_plugin_of_the_service():
    for service, section, _ in table_rows("Select a model"):
        assert SERVICES[service]["command"][1] == section


def test_readme_has_each_service():
    readme = (ROOT / "README.md").read_text()
    for name in COMPOSE["services"]:
        assert f"| `{name}` |" in readme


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
