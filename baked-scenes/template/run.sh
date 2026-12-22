#!/usr/bin/env bash
# setup | preview [scenes] | render [scenes] | build | shots <png|desktop|zoom|mobile> [scenes]
set -euo pipefail
cd "$(dirname "$0")"
PY=.venv/bin/python
cmd=${1:-help}; shift || true
all() { if [ $# -gt 0 ]; then echo "$@"; else $PY -c "import json;print(*json.load(open('scenes.json')))"; fi; }
case $cmd in
  setup)
    uv venv -q --python 3.13 .venv
    uv pip install -q --python $PY bpy numpy opencv-python-headless OpenEXR playwright
    [ -f package.json ] || echo '{"private":true}' > package.json
    npm i --silent three esbuild @phosphor-icons/core @fontsource-variable/dm-sans @pmndrs/assets
    mkdir -p hdr out img
    $PY - <<'E'
import base64,re
for n in 'apartment city dawn forest night park sunset'.split():
    s=open(f'node_modules/@pmndrs/assets/hdri/{n}.exr.js').read();open(f'hdr/{n}.exr','wb').write(base64.b64decode(re.search(r'base64,([^\'"`]+)',s).group(1)))
E
    $PY -c "import sys;from playwright.sync_api import sync_playwright as s
with s() as p:
    try: p.chromium.launch().close()
    except Exception:
        try: p.chromium.launch(channel='chrome').close()
        except Exception: sys.exit(1)" || .venv/bin/playwright install chromium ;;
  preview) l=$(all "$@"); for s in $l; do PCT=36 SPP=8 $PY blender/render.py "$s" | grep -E "^$s .*s$"; done; $PY tools/preview.py $l; echo preview.jpg ;;
  render) l=$(all "$@"); for s in $l; do $PY blender/render.py "$s" | grep -E "^$s .*s$"; done; $PY tools/preview.py $l ;;
  build) $PY tools/export.py; $PY tools/build.py; $PY tools/capture.py poster; $PY tools/build.py ;;
  shots) $PY tools/capture.py "$@" ;;
  *) sed -n 2p "$0" ;;
esac
