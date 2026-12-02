#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Poster HTML -> PNG renderer (headless Chrome).

Usage:
    render_poster.py poster.html poster.png
    render_poster.py src/01-position.html posters/01-position.png
    render_poster.py --all posters/src            # batch: out beside the src dir

Design contract: the page must be exactly 1080x1440 CSS px with
html,body{overflow:hidden}. Export at --scale 2 gives 2160x2880.
1080 wide is the social-media standard: readers see it at ~350px, so
type must be sized for the scaled-down view, not the canvas.

Exit code 1 if a rendered file misses the expected pixel size.
"""

import argparse
import os
import shutil
import struct
import subprocess
import sys
import tempfile

CHROME_CANDIDATES = [
    "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
    "/Applications/Google Chrome Canary.app/Contents/MacOS/Google Chrome Canary",
    "/Applications/Chromium.app/Contents/MacOS/Chromium",
    "/Applications/Microsoft Edge.app/Contents/MacOS/Microsoft Edge",
    "/Applications/Brave Browser.app/Contents/MacOS/Brave Browser",
]


def find_chrome(explicit=None):
    if explicit:
        if os.path.isfile(explicit):
            return explicit
        raise SystemExit("chrome not found at: %s" % explicit)
    for p in CHROME_CANDIDATES:
        if os.path.isfile(p):
            return p
    for name in ("google-chrome", "google-chrome-stable", "chromium",
                 "chromium-browser", "chrome", "msedge"):
        p = shutil.which(name)
        if p:
            return p
    raise SystemExit(
        "no Chrome/Chromium found. Pass --chrome /path/to/binary,\n"
        "or export posters as SVG instead and state that PNG was not produced."
    )


def png_size(path):
    """Read width/height straight from the IHDR chunk (no Pillow needed)."""
    with open(path, "rb") as f:
        head = f.read(26)
    if len(head) < 26 or head[:8] != b"\x89PNG\r\n\x1a\n":
        return None
    return struct.unpack(">II", head[16:24])


def render(chrome, html_path, out_path, scale, size, legacy, no_sandbox):
    html_path = os.path.abspath(html_path)
    out_path = os.path.abspath(out_path)
    os.makedirs(os.path.dirname(out_path) or ".", exist_ok=True)

    # A private profile dir is required: an already-running Chrome would otherwise
    # swallow the flags and exit without writing the screenshot.
    profile = tempfile.mkdtemp(prefix="poster-chrome-")

    w, h = size
    cmd = [
        chrome,
        "--headless" if legacy else "--headless=new",
        "--disable-gpu",
        "--disable-dev-shm-usage",
        "--hide-scrollbars",
        "--no-first-run",
        "--no-default-browser-check",
        "--user-data-dir=%s" % profile,
        "--force-device-scale-factor=%s" % scale,
        "--window-size=%d,%d" % (w, h),
        "--virtual-time-budget=2500",
        "--screenshot=%s" % out_path,
        "file://%s" % html_path,
    ]
    # Inside a sandboxed agent the Chrome GPU process is denied by the OS,
    # which aborts the run unless the Chromium sandbox is disabled.
    if no_sandbox:
        cmd.insert(2, "--no-sandbox")
    try:
        proc = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                              timeout=120)
    finally:
        shutil.rmtree(profile, ignore_errors=True)
    if proc.returncode != 0 or not os.path.isfile(out_path):
        msg = proc.stdout.decode("utf-8", "replace").strip()
        hints = []
        if "GPU process isn't usable" in msg or "sandbox initialization failed" in msg:
            hints.append("retry with --no-sandbox (default on; check --keep-sandbox)")
        if "written to file" in msg and not os.path.isfile(out_path):
            hints.append("Chrome wrote elsewhere; pass an absolute --out path")
        raise SystemExit("render failed: %s\n%s\n%s"
                         % (html_path, "\n".join(hints), msg[-900:]))
    return out_path


def check(out_path, scale, size):
    w, h = size
    got = png_size(out_path)
    if not got:
        return False, "not a PNG"
    ew, eh = int(w * scale), int(h * scale)
    bar = "OK" if got == (ew, eh) else "MISMATCH"
    ratio = got[0] / got[1] if got[1] else 0
    print("  %-46s %dx%d  ratio %.3f  expect %dx%d  %s"
          % (os.path.basename(out_path), got[0], got[1], ratio, ew, eh, bar))
    return got == (ew, eh), bar


def main():
    ap = argparse.ArgumentParser(description="Render 3:4 poster HTML to PNG")
    ap.add_argument("html", nargs="?", help="single html file")
    ap.add_argument("png", nargs="?", help="output png path")
    ap.add_argument("--all", metavar="DIR", help="batch mode: every *.html in DIR")
    ap.add_argument("--out", metavar="DIR", help="output dir for batch mode")
    ap.add_argument("--scale", type=float, default=2, help="device scale factor (default 2)")
    ap.add_argument("--size", default="1080x1440", help="CSS size, default 1080x1440")
    ap.add_argument("--chrome", help="path to Chrome binary")
    ap.add_argument("--legacy-headless", action="store_true", help="use old --headless flag")
    ap.add_argument("--keep-sandbox", action="store_true",
                    help="do not pass --no-sandbox (needed outside agent sandboxes)")
    args = ap.parse_args()

    w, h = (int(x) for x in args.size.lower().split("x"))
    chrome = find_chrome(args.chrome)

    jobs = []
    if args.all:
        src = os.path.abspath(args.all)
        out_dir = os.path.abspath(args.out or os.path.join(os.path.dirname(src), ""))
        for name in sorted(os.listdir(src)):
            if name.lower().endswith(".html"):
                jobs.append((os.path.join(src, name),
                             os.path.join(out_dir, name[:-5] + ".png")))
        if not jobs:
            raise SystemExit("no .html in %s" % src)
    else:
        if not args.html:
            ap.error("give html + png, or use --all DIR")
        png = args.png or os.path.splitext(args.html)[0] + ".png"
        jobs.append((args.html, png))

    print("chrome: %s" % chrome)
    ok_all = True
    for html_path, out_path in jobs:
        print("rendering %s" % os.path.basename(html_path))
        render(chrome, html_path, out_path, args.scale, (w, h),
               args.legacy_headless, not args.keep_sandbox)
        ok, _ = check(out_path, args.scale, (w, h))
        ok_all = ok_all and ok

    if not ok_all:
        print("\nsize mismatch. Usual causes:")
        print("  - html,body not fixed to %dx%d with overflow:hidden" % (w, h))
        print("  - content overflows 1440px, so Chrome clipped the bottom")
        print("  - an old Chrome ignoring --force-device-scale-factor")
        sys.exit(1)
    print("\ndone: %d poster(s)" % len(jobs))


if __name__ == "__main__":
    main()
