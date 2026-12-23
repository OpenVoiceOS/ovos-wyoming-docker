"""The services of the compose file."""

import os
import re
from pathlib import Path

import yaml

ROOT = Path(__file__).parent.parent
COMPOSE_TEXT = (ROOT / "docker-compose.yml").read_text()
COMPOSE = yaml.safe_load(COMPOSE_TEXT)
# The service persona is not a Wyoming server, and has no ports.
SERVICES = {name: service for name, service in COMPOSE["services"].items() if "ports" in service}


def host_port(service: str) -> int:
    variable, default = re.fullmatch(r"\$\{(\w+):-(\d+)\}:8080", SERVICES[service]["ports"][0]).groups()
    return int(os.environ.get(variable, default))
