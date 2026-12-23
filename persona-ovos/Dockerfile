ARG IMAGE=python:3-slim-bookworm
FROM ${IMAGE}
ARG IMAGE

COPY ./requirements.txt/ requirements.txt
RUN pip install -r requirements.txt

RUN useradd --create-home ovos
USER ovos
WORKDIR /home/ovos

# docker-compose.yml mounts persona.json here
CMD ["ovos-persona-server", "--persona", "/persona.json"]
