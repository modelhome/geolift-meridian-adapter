# GeoLift Meridian Adapter

Small Modelfile-compliant adapter model for Modelhome flows.

It accepts `geolift_summary` and emits `marketing_input`, which makes the following linear flow valid on the current platform:

`GeoLift -> geolift-meridian-adapter -> meridian`

The adapter keeps Meridian on its bundled demo dataset by default and derives lightweight `sampling`, `model_spec`, and `response_curve` overrides from the GeoLift summary.

## Build

```bash
docker build -t geolift-meridian-adapter:local geolift-meridian-adapter
```

## Local run

```bash
python geolift-meridian-adapter/runner.py geolift-meridian-adapter/demo_input.json
```
