# AGENTS.md

`ovos-wyoming-docker` is a compose file that builds one image for each OVOS Wyoming service.

## Layout

- `docker-compose.yml`: one service for each plugin. `Dockerfile` builds all Wyoming services.
- `config/mycroft.conf`: the language, models and wake words of all services.
- `persona-ovos/`: the agent service for Assist.
- `tests/test_services.py` checks the files without a container. `tests/test_requests.py`
  sends requests to running services.

## Tests

```bash
uv run --no-project --with pytest,pyyaml,wyoming pytest tests/test_services.py
```

## Rules

- A new service needs a row in `README.md`, a port in `.env.example`, and an entry in the
  matrix of `.github/workflows/test.yml`.
- The tests read the tables of `docs/models.md`.
