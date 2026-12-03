#!/usr/bin/env bash
# 打市场包：只装运行时需要的四样东西，顶层平铺（解压即 skill 目录）。
#
#   ./scripts/pack.sh
#   → dist/oss-repo-teardown-market.zip
#
# 刻意不装：README / CHANGELOG / LICENSE / docs / dist 自身。
# 包里多一份文档，读者的模型就会多读一份不存在于实现里的描述。
set -euo pipefail

cd "$(dirname "$0")/.."
OUT="dist/oss-repo-teardown-market.zip"

mkdir -p dist
rm -f "$OUT"

zip -rq "$OUT" SKILL.md assets references scripts \
  -x "*.DS_Store" -x "__pycache__/*" -x "*.pyc" -x "scripts/pack.sh"

echo "→ $OUT"
unzip -l "$OUT" | tail -3
