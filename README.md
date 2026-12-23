# OVOS Wyoming Docker

A collection of Docker images for running [OVOS](https://openvoiceos.org) services using the [Wyoming Protocol](https://github.com/Rhasspy/wyoming). Use these images to run TTS, STT, and wake word services with Docker and Docker Compose.

![OVOS Wyoming plugins](https://github.com/user-attachments/assets/cc5e69ae-7549-45a9-a48f-94d57d07129c)

---

## Getting started

### Start the services

```bash
docker compose up -d
```

This builds and starts three services. The first start downloads the models.

| Service | Plugin | Port |
|---|---|---|
| `stt` | `ovos-stt-plugin-fasterwhisper` | 10502 |
| `tts` | `ovos-tts-plugin-piper` | 10606 |
| `wakeword` | `ovos-ww-plugin-vosk` | 10900 |

These services start only with their profile, for example
`docker compose --profile tts-nos up -d`:

| Service | Plugin | Port | Notes |
|---|---|---|---|
| `stt-chromium` | `ovos-stt-plugin-chromium` | 10500 | Sends the audio to Google. |
| `stt-server` | `ovos-stt-plugin-server` | 10501 | Sends the audio to an OVOS STT server: a public one, if the configuration has no `urls`. |
| `tts-server` | `ovos-tts-plugin-server` | 10600 | Sends the text to an OVOS TTS server: a public one, if the configuration has no `host`. |
| `tts-nos` | `ovos-tts-plugin-nos` | 10604 | Galician. |

### Add to Home Assistant

Add each service with the Wyoming integration: enter the address of the Docker host
and the port of the service. Home Assistant does not discover the services by itself.

![image](https://github.com/user-attachments/assets/ad44dbea-1cae-4dbd-9a9d-0bdb9688f98f)

![image](https://github.com/user-attachments/assets/4c8ebdca-cc80-4747-ab3a-9a4b23d70343)

Point your Wyoming satellites to OVOS.

![image](https://github.com/user-attachments/assets/e71a9a4b-8a47-418c-9ab8-529264c8ad3b)

---

## Configuration

All services read [`config/mycroft.conf`](config/mycroft.conf): the language, the
models, the voices and the wake words. Restart the services after a change.

To use another file or other ports, copy `.env.example` to `.env` and change the values.

For another OVOS plugin, copy a service in `docker-compose.yml` and change the build
argument `PLUGINS` and the option `--plugin-name`. The build argument `APT_PACKAGES`
installs the programs that a plugin runs. A TTS plugin must write WAV files.

---

## Testing

`docker compose ps` shows `healthy` when a server answers. See
[`tests/test_services.py`](tests/test_services.py) for the checks of all services.

---

## Feedback and contributions

Pull requests are welcome. For a major change, open an issue first to discuss the change.

---

## Related projects

- [OpenVoiceOS/ovos-core](https://github.com/OpenVoiceOS/ovos-core) — the OVOS assistant core.
- [Rhasspy/wyoming](https://github.com/Rhasspy/wyoming) — the Wyoming Protocol used by these services.

## Credits

Developed by [TigreGótico](https://tigregotico.pt) for
[OpenVoiceOS](https://openvoiceos.org).

[![NGI0 Commons Fund](./ngi.png)](https://nlnet.nl/project/OpenVoiceOS)

This project was funded through the [NGI0 Commons Fund](https://nlnet.nl/commonsfund),
a fund established by [NLnet](https://nlnet.nl) with financial support from the
European Commission's [Next Generation Internet](https://ngi.eu) programme, under
the aegis of [DG Communications Networks, Content and Technology](https://commission.europa.eu/about-european-commission/departments-and-executive-agencies/communications-networks-content-and-technology_en)
under grant agreement No [101135429](https://cordis.europa.eu/project/id/101135429).
