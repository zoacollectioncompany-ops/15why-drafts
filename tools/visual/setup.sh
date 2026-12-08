#!/usr/bin/env bash
# One-time setup for the visual toolkit in a fresh cloud container (~10–60 s).
set -e
command -v uv >/dev/null || pip install -q --break-system-packages uv
[ -x /tmp/bpyenv/bin/python ] || uv venv -q -p 3.11 /tmp/bpyenv
/tmp/bpyenv/bin/python -c "import bpy" 2>/dev/null || uv pip install -q -p /tmp/bpyenv/bin/python bpy
pip install -q --break-system-packages numpy pillow opencv-python-headless 2>/dev/null || true
/tmp/bpyenv/bin/python -c "import bpy; print('bpy', bpy.app.version_string)"
