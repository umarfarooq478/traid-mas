# Explainer video

- `carma_explainer.mp4`: 10.5 min, 1080p, voice-over with an embedded English subtitle track.
- `carma_explainer.srt`: the same subtitles as a separate file (for YouTube etc.).

## Rebuild (Linux)
Needs `ffmpeg`, `pip install kokoro-onnx soundfile pillow`, and the Lato + JetBrains Mono fonts.
Download `kokoro-v1.0.onnx` and `voices-v1.0.bin` from the kokoro-onnx GitHub release `model-files-v1.0` into `models/`.

    cd video/source
    python build.py ../carma_explainer.mp4                  # default female voice
    VOICE=am_michael python build.py ../carma_male.mp4      # male voice

Narration text is in `script.py`; the slides are drawn in `render.py`. All numbers come from `results/RESULTS.md`.
