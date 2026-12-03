#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""把 themes.css 里的浅色 token 同步到评审板 board.html。

改完配色不用手抄 hex —— 跑一次这个脚本，色板和列标自动跟上（在仓库根目录执行）：
    python3 docs/themes/sync_board.py assets/themes.css docs/themes/board.html

只替换三处：每列的底色 / 主色 / 强调色块与其 hex 标签，以及列标底色。
看板是这套 token 的通用评审板，不属于任何被分析的项目。
"""

import re
import sys

def light_tokens(css, letter):
    m = re.search(r'html\[data-theme="%s-light"\]\{(.*?)\n\}' % letter, css, re.S)
    if not m:
        m = re.search(r'html, html\[data-theme="%s-light"\]\{(.*?)\n\}' % letter, css, re.S)
    body = m.group(1)
    get = lambda k: re.search(r'--%s:(#[0-9A-Fa-f]{6})' % k, body).group(1).upper()
    return get('bg'), get('b700'), get('a600')


def main():
    css_path, board_path = sys.argv[1], sys.argv[2]
    css = open(css_path, encoding='utf-8').read()
    board = open(board_path, encoding='utf-8').read()

    for letter in 'abcde':
        bg, b, a = light_tokens(css, letter)
        # 定位该列 section，只在这一段内替换
        sm = re.search(r'(<section class="col" data-k="%s">)(.*?)(</section>)' % letter.upper(),
                       board, re.S)
        if not sm:
            raise SystemExit('section %s not found' % letter.upper())
        seg = sm.group(2)
        blocks = list(re.finditer(r'<div style="background:#([0-9A-Fa-f]{6})"><span>([0-9A-Fa-f]{6})</span></div>', seg))
        if len(blocks) != 3:
            raise SystemExit('expected 3 swatches in %s, found %d' % (letter.upper(), len(blocks)))
        for blk, new in zip(blocks, (bg, b, a)):
            seg = seg.replace(blk.group(0),
                              '<div style="background:%s"><span>%s</span></div>' % (new, new.lstrip('#')),
                              1)
        board = board[:sm.start(2)] + seg + board[sm.end(2):]

        # 列标底色跟着主色走
        board = re.sub(r'(\.col\[data-k="%s"\] \.tag\{background:)#[0-9A-Fa-f]{6}' % letter.upper(),
                       r'\g<1>' + b, board)

    open(board_path, 'w', encoding='utf-8').write(board)
    print('board synced from %s' % css_path)


if __name__ == '__main__':
    main()
