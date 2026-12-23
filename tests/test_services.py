"""Check the compose file, the configuration and the documentation, without a container.

    uv run --no-project --with pytest,pyyaml,wyoming pytest tests/test_services.py
"""

import json
import re
import shutil
import subprocess

import pytest
import yaml

from services import COMPOSE, COMPOSE_TEXT, ROOT, SERVICES, host_port

MODELS_TEXT = (ROOT / "docs" / "models.md").read_text()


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


def test_the_workflow_tests_each_service():
    workflow = yaml.safe_load((ROOT / ".github" / "workflows" / "test.yml").read_text())
    assert set(workflow["jobs"]["service"]["strategy"]["matrix"]["service"]) == set(COMPOSE["services"])


def test_readme_has_each_service():
    readme = (ROOT / "README.md").read_text()
    for name in COMPOSE["services"]:
        assert f"| `{name}` |" in readme


def test_the_wake_word_of_the_configuration_exists():
    config = json.loads((ROOT / "config" / "mycroft.conf").read_text())
    assert config["listener"]["wake_word"] in config["hotwords"]
