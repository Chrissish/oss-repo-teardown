#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""按 artifacts.md 的字数口径核 intro.md。

口径：汉字逐字计；一串连续英文、一串连续数字各算 1；标点、空白、其他符号不计。
这条口径是给「≤500 字」这类约束用的，跟 Word 的「字数」不是一回事，手数一定对不上。

用法：
    python3 scripts/count_intro.py out/intro.md
    python3 scripts/count_intro.py out/intro.md --quiet   # 只输出总计

退出码：0 合格；1 超限或缺段。（脚本只报数，不改文。）
"""

import argparse
import re
import sys

CJK = re.compile(r"[\u3400-\u4dbf\u4e00-\u9fff]")
LATIN = re.compile(r"[A-Za-z0-9][A-Za-z0-9.\-_/+%]*")

TARGET_MIN, TARGET_MAX, HARD_MAX = 320, 480, 500


def count(text: str) -> int:
    """汉字逐字 + 连写字母数字串各计 1。"""
    return len(CJK.findall(text)) + len(LATIN.findall(text))


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("path")
    ap.add_argument("--quiet", action="store_true")
    args = ap.parse_args()

    raw = open(args.path, encoding="utf-8").read()

    # 注释行（末行的字数标记）不进正文
    body = "\n".join(line for line in raw.splitlines() if not line.strip().startswith("<!--"))
    paras = [p.strip() for p in re.split(r"\n\s*\n", body) if p.strip()]
    # 删掉 Markdown 引用/标题/列表前缀，只留字
    paras = [re.sub(r"^(?:[>#\-*]+\s*)+", "", p) for p in paras]

    counts = [count(p) for p in paras]
    total = sum(counts)

    if not args.quiet:
        for i, (p, c) in enumerate(zip(paras, counts), 1):
            head = p[:18].replace("\n", " ")
            print(f"  段 {i}  {c:>4} 字   {head}…")
        print(f"  合计    {total:>4} 字   （目标 {TARGET_MIN}–{TARGET_MAX}，上限 {HARD_MAX}）")

    problems = []
    if len(paras) != 5:
        problems.append(f"段数 {len(paras)}，应为 5 段")
    if total > HARD_MAX:
        problems.append(f"超上限 {total - HARD_MAX} 字")
    if total < TARGET_MIN:
        problems.append(f"缺 {TARGET_MIN - total} 字")

    if problems:
        print("✗ " + "；".join(problems), file=sys.stderr)
        return 1

    print(f"✓ 合格。末行注释写：<!-- {total} 字 · 档位 -->")
    return 0


if __name__ == "__main__":
    sys.exit(main())
