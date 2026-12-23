# One image for each service: SERVER is stt, tts or wakeword, and PLUGINS are the
# OVOS plugins to install from PyPI. APT_PACKAGES are the programs that they run.
FROM ghcr.io/astral-sh/uv:0.12 AS uv
FROM python:3.12-slim-bookworm

ARG APT_PACKAGES=""
RUN if [ -n "$APT_PACKAGES" ]; then \
        apt-get update \
        && apt-get install -y --no-install-recommends $APT_PACKAGES \
        && rm -rf /var/lib/apt/lists/*; \
    fi

ARG SERVER
ARG PLUGINS
COPY --from=uv /uv /usr/local/bin/uv
RUN test -n "$SERVER" && test -n "$PLUGINS" \
    && uv pip install --system --no-cache --prerelease=allow \
        "wyoming-ovos-$SERVER>=0.2.1a4" $PLUGINS

# /models holds what the plugins download. A new volume takes its owner from here.
RUN useradd --uid 1000 --create-home ovos \
    && mkdir -p /models \
    && chown ovos:ovos /models
ENV SERVER=$SERVER \
    XDG_DATA_HOME=/models/data \
    XDG_CACHE_HOME=/models/cache \
    PYTHONUNBUFFERED=1
USER ovos
WORKDIR /home/ovos
VOLUME /models

COPY healthcheck.py /usr/local/bin/healthcheck.py
# The first start can download a model before the server listens.
HEALTHCHECK --interval=60s --timeout=15s --start-period=10m --start-interval=5s \
    CMD ["python", "/usr/local/bin/healthcheck.py"]

EXPOSE 8080
ENTRYPOINT ["sh", "-c", "exec wyoming-ovos-$SERVER --uri tcp://0.0.0.0:8080 \"$@\"", "--"]
