# Build:
#   docker build -t geolift-meridian-adapter:local .
#
# Run:
#   docker run --rm geolift-meridian-adapter:local

FROM python:3.12-slim

WORKDIR /app

ENV PIP_NO_CACHE_DIR=1

RUN python -m pip install -U pip \
    && python -m pip install polars

COPY runner.py ./
COPY fixtures ./fixtures

ENTRYPOINT ["python", "runner.py"]
CMD ["fixtures/geolift_summary.json"]
