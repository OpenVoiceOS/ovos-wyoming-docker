# Services and models
<!-- agent-hint
covers: models, languages, GPU settings, older images, the persona service
source: docker-compose.yml, config/mycroft.conf, persona-ovos/
generated: no
verify: uv run --no-project --with pytest,pyyaml,wyoming pytest -q tests/test_services.py
see: index.md
-->

The compose file has one service for each plugin. The model and the language are values
in `config/mycroft.conf`.

- [Select a model](#select-a-model)
- [Change from the older images](#change-from-the-older-images)
- [The older images](#the-older-images)
- [Images without a service](#images-without-a-service)
- [NVIDIA GPU](#nvidia-gpu)
- [AMD GPU with ROCm](#amd-gpu-with-rocm)
- [The persona service](#the-persona-service)

## Select a model

Write the model and the language in the section of the plugin. For example, the Galician
model `zuazo/whisper-tiny-gl` for the service `stt-whisper`:

```json
{
  "stt": {
    "ovos-stt-plugin-whisper": {
      "model": "zuazo/whisper-tiny-gl",
      "lang": "gl-ES",
      "use_cuda": false
    }
  }
}
```

Then start the service with its profile:

```bash
docker compose --profile stt-whisper up -d
```

| Service | Section | Default |
|---|---|---|
| `stt-whisper` | `ovos-stt-plugin-whisper` | `openai/whisper-tiny` |
| `stt-citrinet` | `ovos-stt-plugin-citrinet` | the English model |
| `stt-nemo` | `ovos-stt-plugin-nemo` | the model of the plugin for the top-level `lang` |

The service downloads the model at the first start and keeps it in its volume. To run two
models at the same time, copy the service, and give the copy its own port, volume and
configuration file.

## Change from the older images

The older setup had one image for each model. Before you start the new services, stop and
remove the older containers, because some ports are the same. In the folder of this repository,
this command removes them:

```bash
docker compose down --remove-orphans
```

| | Older setup | This setup |
|---|---|---|
| Images | `ovos-wyoming-<name>`, from a registry account | `ovos-wyoming-<server>-<plugin>`, built on your computer |
| Services | `wyoming-ovos-<name>`, `ovos-assist-agent` | the names in the tables above, `persona` |
| Ports | 10500, 10501, 10600, 10604, 10605, 10900 | the same ports for the same plugins |
| Ports 10601 to 10603 | Matxa, Google Translate, Mimic | [no service](#images-without-a-service) |
| Models | in the image, one image for each model | in a volume, set in the configuration |
| Configuration | `${CONFIG_BASE_DIR}/mycroft.conf` | `config/mycroft.conf`, or the file in `MYCROFT_CONF` |

The table in [The older images](#the-older-images) gives the service, the
model and the language for each older image.

## The older images

Each row is one older image, without the account name. An empty cell means that the value
is not necessary. An image with the suffix `-rocm` has the row of the same name, plus the
settings in [AMD GPU with ROCm](#amd-gpu-with-rocm).

| Old image | Service | `model` | `lang` |
|---|---|---|---|
| `ovos-wyoming-stt-mynorthai-large` | `stt-whisper` | `my-north-ai/whisper-large-v3-pt` | `pt-PT` |
| `ovos-wyoming-stt-mynorthai-medium` | `stt-whisper` | `my-north-ai/whisper-medium-pt` | `pt-PT` |
| `ovos-wyoming-stt-mynorthai-small` | `stt-whisper` | `my-north-ai/whisper-small-pt` | `pt-PT` |
| `ovos-wyoming-stt-whisper` | `stt-whisper` | `projecte-aina/whisper-large-v3-ca-3catparla` | `ca-ES` |
| `ovos-wyoming-stt-whisper-aina` | `stt-whisper` | `projecte-aina/whisper-large-v3-ca-3catparla` | `ca-ES` |
| `ovos-wyoming-stt-whisper-base` | `stt-whisper` | `openai/whisper-base` |  |
| `ovos-wyoming-stt-whisper-large` | `stt-whisper` | `openai/whisper-large-v3` |  |
| `ovos-wyoming-stt-whisper-medium` | `stt-whisper` | `openai/whisper-medium` |  |
| `ovos-wyoming-stt-whisper-small` | `stt-whisper` | `openai/whisper-small` |  |
| `ovos-wyoming-stt-whisper-tiny` | `stt-whisper` | `openai/whisper-tiny` |  |
| `ovos-wyoming-stt-whisper-turbo` | `stt-whisper` | `openai/whisper-large-v3-turbo` |  |
| `ovos-wyoming-stt-whisper-zuazo-base-ca` | `stt-whisper` | `zuazo/whisper-base-ca` | `ca-ES` |
| `ovos-wyoming-stt-whisper-zuazo-base-es` | `stt-whisper` | `zuazo/whisper-base-es` | `es-ES` |
| `ovos-wyoming-stt-whisper-zuazo-base-eu` | `stt-whisper` | `zuazo/whisper-base-eu` | `eu-ES` |
| `ovos-wyoming-stt-whisper-zuazo-base-gl` | `stt-whisper` | `zuazo/whisper-base-gl` | `gl-ES` |
| `ovos-wyoming-stt-whisper-zuazo-large-ca` | `stt-whisper` | `zuazo/whisper-large-v3-ca` | `ca-ES` |
| `ovos-wyoming-stt-whisper-zuazo-large-es` | `stt-whisper` | `zuazo/whisper-large-v3-es` | `es-ES` |
| `ovos-wyoming-stt-whisper-zuazo-large-eu` | `stt-whisper` | `zuazo/whisper-large-v3-eu` | `eu-ES` |
| `ovos-wyoming-stt-whisper-zuazo-large-gl` | `stt-whisper` | `zuazo/whisper-large-v3-gl` | `gl-ES` |
| `ovos-wyoming-stt-whisper-zuazo-medium-ca` | `stt-whisper` | `zuazo/whisper-medium-ca` | `ca-ES` |
| `ovos-wyoming-stt-whisper-zuazo-medium-es` | `stt-whisper` | `zuazo/whisper-medium-es` | `es-ES` |
| `ovos-wyoming-stt-whisper-zuazo-medium-eu` | `stt-whisper` | `zuazo/whisper-medium-eu` | `eu-ES` |
| `ovos-wyoming-stt-whisper-zuazo-medium-gl` | `stt-whisper` | `zuazo/whisper-medium-gl` | `gl-ES` |
| `ovos-wyoming-stt-whisper-zuazo-small-ca` | `stt-whisper` | `zuazo/whisper-small-ca` | `ca-ES` |
| `ovos-wyoming-stt-whisper-zuazo-small-es` | `stt-whisper` | `zuazo/whisper-small-es` | `es-ES` |
| `ovos-wyoming-stt-whisper-zuazo-small-eu` | `stt-whisper` | `zuazo/whisper-small-eu` | `eu-ES` |
| `ovos-wyoming-stt-whisper-zuazo-small-gl` | `stt-whisper` | `zuazo/whisper-small-gl` | `gl-ES` |
| `ovos-wyoming-stt-whisper-zuazo-tiny-ca` | `stt-whisper` | `zuazo/whisper-tiny-ca` | `ca-ES` |
| `ovos-wyoming-stt-whisper-zuazo-tiny-es` | `stt-whisper` | `zuazo/whisper-tiny-es` | `es-ES` |
| `ovos-wyoming-stt-whisper-zuazo-tiny-eu` | `stt-whisper` | `zuazo/whisper-tiny-eu` | `eu-ES` |
| `ovos-wyoming-stt-whisper-zuazo-tiny-gl` | `stt-whisper` | `zuazo/whisper-tiny-gl` | `gl-ES` |
| `ovos-wyoming-citrinet` | `stt-citrinet` |  |  |
| `ovos-wyoming-citrinet-ca` | `stt-citrinet` |  | `ca` |
| `ovos-wyoming-citrinet-de` | `stt-citrinet` |  | `de` |
| `ovos-wyoming-citrinet-en` | `stt-citrinet` |  | `en` |
| `ovos-wyoming-citrinet-es` | `stt-citrinet` |  | `es` |
| `ovos-wyoming-citrinet-fr` | `stt-citrinet` |  | `fr` |
| `ovos-wyoming-citrinet-it` | `stt-citrinet` |  | `it` |
| `ovos-wyoming-citrinet-nl` | `stt-citrinet` |  | `nl` |
| `ovos-wyoming-citrinet-pt` | `stt-citrinet` |  | `pt` |
| `ovos-wyoming-citrinet-uk` | `stt-citrinet` |  | `uk` |
| `ovos-wyoming-stt-hitz` | `stt-nemo` | `stt_eu_conformer_ctc_large` | `eu` |
| `ovos-wyoming-stt-nemo` | `stt-nemo` |  |  |
| `ovos-core` | `persona` |  |  |
| `ovos-wyoming-chromium` | `stt-chromium` |  |  |
| `ovos-wyoming-stt-servers` | `stt-server` |  |  |
| `ovos-wyoming-tts-nos` | `tts-nos` |  |  |
| `ovos-wyoming-tts-sam` | `tts-sam` |  |  |
| `ovos-wyoming-tts-servers` | `tts-server` |  |  |
| `ovos-wyoming-wakewords` | `wakeword` |  |  |

## Images without a service

| Old image | Reason |
|---|---|
| `ovos-wyoming-tts-google-tx` | `ovos-tts-plugin-google-tx` 1.0.6a1 writes MP3. The server needs WAV and does not start. |
| `ovos-wyoming-tts-matxa` | `ovos-tts-plugin-matxa-multispeaker-cat` 0.0.1a5 gives the argument `lang` to the TTS class of `ovos-plugin-manager`, which does not accept it. The server does not start. |
| `ovos-wyoming-tts-mimic` | `ovos-tts-plugin-mimic` 0.4.2a1 does not contain the program `mimic`, and Debian has no package for it. The older image used a package for Ubuntu 18.04 from a third-party repository. |

The older wake word image also had `ovos-ww-plugin-precise-lite`. Its version 0.1.6 needs
`ovos-plugin-manager>=1.0.0,<2.0.0`, and `wyoming-ovos-wakeword` needs `>=2.2.0`. The
service `wakeword` uses `ovos-ww-plugin-vosk` for the same wake word.

## NVIDIA GPU

The images contain torch for the CPU. The build argument `TORCH_BACKEND` selects a CUDA
version, for example `cu128`. Build the image again after the change, as in
[Configuration](../README.md#configuration). This build is not tested. The container also needs access to
the GPU, and `use_cuda` must be `true` in the section of the plugin.

## AMD GPU with ROCm

This build is not tested on an AMD GPU. The build argument `BASE_IMAGE` replaces the base
image. `rocm/pytorch` contains torch for ROCm in the system Python, and the build installs
the plugin into the same Python. The older `-rocm` images used the same base image. Its
download size is more than 12 GB.

Write this in `docker-compose.override.yml`. The number in `group_add` is the group of
`/dev/kfd` on the host: `stat -c %g /dev/kfd`.

```yaml
services:
  stt-whisper:
    build:
      args:
        BASE_IMAGE: rocm/pytorch:latest
    devices: [/dev/kfd, /dev/dri]
    group_add: ["992"]
```

Build the image, and make sure that it still has the torch for ROCm. The version must contain
`rocm`:

```bash
docker compose build stt-whisper
docker compose run --rm --entrypoint python3 stt-whisper -c "import torch; print(torch.__version__)"
```

Set `use_cuda` to `true` in the section of the plugin, as in the `gpu.conf` files of the
older images. ROCm uses the same name.

```json
{
  "stt": {
    "ovos-stt-plugin-whisper": {
      "model": "openai/whisper-large-v3-turbo",
      "use_cuda": true
    }
  }
}
```

The older `-rocm` images were variants of the Whisper, MyNorthAI, HiTZ and NeMo images.

## The persona service

`persona` is not a Wyoming server. It gives OVOS to Home Assistant as an agent, through
the Ollama integration on port 8337. It needs a running `ovos-core`, and connects to the
messagebus at `127.0.0.1:8181`. The file `persona-ovos/persona.json` sets the address.
The container reads the file as a normal user, usually with the ID 1000. That user must have
permission to read it. After a change, restart the service with `docker compose restart persona`.

The container uses the network of the host. The API listens on all addresses of the host, it has
no password, and it accepts requests from all web pages. Use a firewall to limit the devices
that can connect.

The agent plugin is `ovos-messagebus`. The older solver `ovos-solver-bus-plugin` is not in
`ovos-bus-client` 2.0 and later. If you have your own `persona.json`, change the name.

---
[Home](index.md)
