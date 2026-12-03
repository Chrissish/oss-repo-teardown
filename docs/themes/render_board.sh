#!/usr/bin/env bash
# 重出配色评审板的缩略图，再重出整板。
#
#   ./docs/themes/render_board.sh
#
# 缩略图不是手工截的：每张都是 assets/poster-3x4.html 换 data-theme 后的实渲。
# 改模板、改文案、改 token 之后必须跑一次，否则看板上会留着上一个项目的旧画面
# —— 这件事已经出过一次（看板里曾留着别的项目「P/D 编排」的图）。
set -euo pipefail

cd "$(dirname "$0")/../.."
ROOT="$PWD"
CHROME="/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"

[ -x "$CHROME" ] || { echo "找不到 Chrome：$CHROME" >&2; exit 1; }

for t in a-light a-dark b-light b-dark c-light c-dark d-light d-dark e-light e-dark; do
  "$CHROME" --headless=new --disable-gpu --no-sandbox --hide-scrollbars \
    --screenshot="$ROOT/docs/themes/$t.png" --window-size=1080,1440 \
    "file://$ROOT/assets/poster-3x4.html#$t" 2>/dev/null
  echo "  $t.png"
done

"$CHROME" --headless=new --disable-gpu --no-sandbox --hide-scrollbars \
  --screenshot="$ROOT/docs/themes/_board.png" --window-size=2160,1600 \
  "file://$ROOT/docs/themes/board.html" 2>/dev/null
echo "→ docs/themes/_board.png（整板 2160×1600）"
