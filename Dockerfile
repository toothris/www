ARG SHA=1881c05f01b230414fa4b1fc23f0ac4890a34d1ebdfddbf8e06324dc0bf02ff3
FROM python:3.12-bookworm@sha256:${SHA} AS sources
WORKDIR /build
COPY toothris-www/setup/*.lock toothris-www/setup/fetch.py ./
RUN --mount=type=cache,target=/cache,sharing=locked python fetch.py

FROM scratch
COPY --from=sources /arch/ /
WORKDIR /toothris-www
COPY --from=sources /site/ ./
COPY toothris-www/ ./
COPY artificial_sweetener.xm run/
RUN --network=none --mount=from=sources,source=/mirror,target=/mirror \
    bash -l /toothris-www/setup/setup.sh
RUN --network=none sudo -u user bash -l /toothris-www/setup/as-user.sh
