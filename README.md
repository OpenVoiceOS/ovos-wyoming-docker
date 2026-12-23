# OVOS Wyoming Docker
<!-- agent-hint
covers: the services, how to start them and how to add them to Home Assistant
source: docker-compose.yml, config/mycroft.conf, Dockerfile
generated: no
verify: for p in 10502 10606 10900; do grep -q ":-$p}:8080" docker-compose.yml && grep -v '^verify:' README.md | grep -q "$p" || exit 1; done
see: docs/index.md
-->

A collection of Docker images for running [OVOS](https://openvoiceos.org) services using the [Wyoming Protocol](https://github.com/Rhasspy/wyoming). Use these images to run TTS, STT, and wake word services with Docker and Docker Compose.

![OVOS assist via ollama integration](https://github.com/user-attachments/assets/906befdb-1c7d-4580-9f7e-039bf6c75b73)

![OVOS Wyoming plugins](https://github.com/user-attachments/assets/cc5e69ae-7549-45a9-a48f-94d57d07129c)

---

## Getting started

### Start the services

```bash
git clone https://github.com/OpenVoiceOS/ovos-wyoming-docker
cd ovos-wyoming-docker
docker compose up -d
```

This builds and starts three services. The first start downloads the models. Wait until
`docker compose ps` shows `healthy` for each service before you add it to Home Assistant.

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
| `tts-sam` | `ovos-tts-plugin-SAM` | 10605 | English. Compiles SAM for the first request. |
| `stt-whisper` | `ovos-stt-plugin-whisper` | 10503 | Whisper models of Hugging Face. |
| `stt-citrinet` | `ovos-stt-plugin-citrinet` | 10504 | One small model for each of nine languages. |
| `stt-nemo` | `ovos-stt-plugin-nemo` | 10505 | NVIDIA NeMo models. |
| `persona` | | 8337 | Not a Wyoming server: OVOS as an agent for Assist. Needs a running `ovos-core`, which this repository does not contain. |

[Services and models](docs/models.md) has the models, the languages, and the GPU settings.

### Add to Home Assistant

1. In Home Assistant, open **Settings > Devices & services > Add integration > Wyoming
   Protocol**. In **Host**, give the address of the Docker host. In **Port**, give `10502`.
2. Do step 1 again with port `10606`, and again with port `10900`.
3. Open **Settings > Voice assistants**, select **Add assistant**, and set:

| Setting | Value |
| :--- | :--- |
| **Speech-to-text** | `ovos-stt-plugin-fasterwhisper` |
| **Text-to-speech** | `ovos-tts-plugin-piper` |
| **Add streaming wake word** (menu of the dialog), **Wake word engine** | `ovos-wakeword-plugins` |
| **Wake word** | keep the entry that Home Assistant selects, `wake-word via ovos-ww-plugin-vosk` |

The selected wake word is "hey mycroft". Other wake words of the service have the same label.

Home Assistant does not discover the services by itself. A wake word needs a voice device that
sends its audio to Home Assistant.

![image](https://github.com/user-attachments/assets/ad44dbea-1cae-4dbd-9a9d-0bdb9688f98f)

![image](https://github.com/user-attachments/assets/4c8ebdca-cc80-4747-ab3a-9a4b23d70343)

The service `persona` is an agent for Assist. Add it with the Ollama integration, at port 8337.
It has no password: each device on your network can use it. See
[The persona service](docs/models.md#the-persona-service).

![image](https://github.com/user-attachments/assets/18e28f47-7acf-4f36-a121-4451cec66a38)

![image](https://github.com/user-attachments/assets/9f6ed44a-8303-49ee-ae9b-29604bfb38f6)

Point your Wyoming satellites to OVOS.

![image](https://github.com/user-attachments/assets/e71a9a4b-8a47-418c-9ab8-529264c8ad3b)

---

## Configuration

All Wyoming services read [`config/mycroft.conf`](config/mycroft.conf): the language, the
models, the voices and the wake words. The containers read the file as a normal user, usually
with the ID 1000. That user must have permission to read it. Restart each service that uses the
change, by its name:

```bash
docker compose restart stt
```

Without a name, `docker compose restart` leaves out the services that have a profile, and gives
no error.

To use another file or other ports, copy `.env.example` to `.env` and change the values.

`docker compose up` does not build an image again when it exists. After a change of a build
argument, or to get newer plugins, build the image and start the service:

```bash
docker compose build --pull --no-cache stt
docker compose up -d stt
```

### Another plugin

Copy a service in `docker-compose.yml`, and change all of these in the copy:

- the name of the service, and the name in `image`
- the build argument `PLUGINS`, and the option `--plugin-name`
- the port, and the name of the volume, here and in the list `volumes` at the end of the file

The build argument `APT_PACKAGES` installs the programs that a plugin runs. A TTS plugin must
write WAV files.

---

## Documentation

| Page | What you get there |
| :--- | :--- |
| [Documentation index](docs/index.md) | the pages in reading order |
| [Services and models](docs/models.md) | models, languages, GPU settings, the persona service |
| [Change from the older images](docs/models.md#change-from-the-older-images) | the services that replace the images of a registry |

---

## Testing

`docker compose ps` shows `healthy` when a Wyoming server answers. `persona` has no health check.
[`tests/test_services.py`](tests/test_services.py) checks the files without a container.
[`tests/test_requests.py`](tests/test_requests.py) sends a real request to each running
service, and needs `espeak-ng` on your computer.

---

## Feedback and contributions

Pull requests are welcome. For a major change, open an issue first to discuss the change.

---

## Related projects

- [OpenVoiceOS/ovos-core](https://github.com/OpenVoiceOS/ovos-core): the OVOS assistant core.
- [Rhasspy/wyoming](https://github.com/Rhasspy/wyoming): the Wyoming Protocol of these services.

## Credits

Developed by [TigreGótico](https://tigregotico.pt) for
[OpenVoiceOS](https://openvoiceos.org).

[![NGI0 Commons Fund](./ngi.png)](https://nlnet.nl/project/OpenVoiceOS)

This project was funded through the [NGI0 Commons Fund](https://nlnet.nl/commonsfund),
a fund established by [NLnet](https://nlnet.nl) with financial support from the
European Commission's [Next Generation Internet](https://ngi.eu) programme, under
the aegis of [DG Communications Networks, Content and Technology](https://commission.europa.eu/about-european-commission/departments-and-executive-agencies/communications-networks-content-and-technology_en)
under grant agreement No [101135429](https://cordis.europa.eu/project/id/101135429).
