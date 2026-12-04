#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Figure layout checker for hand-written inline SVG (headless Chrome).

Usage:
    check_figure.py overview.html
    check_figure.py posters/src/01-positioning.html
    check_figure.py --all posters/src --width 1080
    check_figure.py --width 1400 overview.html
    check_figure.py --all posters/src --strict     # warnings also fail

What it catches (these are the two defects that survive eyeballing):
  E1 文字超框     text bbox escapes the rect that contains it
  E2 文字出画布   text bbox crosses the SVG viewBox edge (silently clipped)
  W1 同排未对齐   two rects in one row whose top/height differ by 1.5-14px
  W2 同列未对齐   two rects in one column whose left/width differ by 1.5-14px
  W3 文字重叠     two <text> nodes whose glyph boxes overlap

Why 1.5-14px: 0 is aligned, >14 is a genuinely different row/column.
The near-miss band is the only zone where "looks aligned" is a bug.

Exit code 1 if any E-level problem is found (or any W with --strict).
Requires Chrome/Chromium; the file must open standalone in a browser.
"""

import argparse
import html
import json
import os
import re
import shutil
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

PROBE = r"""
<script>
(function(){
  function r1(n){ return Math.round(n*10)/10; }
  function run(){
    var out={figures:[],errors:0,warnings:0,viewport:window.innerWidth};
    var svgs=document.querySelectorAll('svg');
    for(var si=0; si<svgs.length; si++){
      var svg=svgs[si];
      var sr=svg.getBoundingClientRect();
      if(sr.width<20||sr.height<20) continue;
      var vb=null;
      try{ vb=svg.viewBox.baseVal; }catch(e){}
      if(!vb||!vb.width||!vb.height) continue;
      // preserveAspectRatio defaults to xMidYMid meet: content is scaled by the
      // smaller ratio and centred, so the element box and the viewBox do not share
      // an origin. Mapping must use k=min(w,h) plus the centring offsets, or every
      // figure inside a stretched flex box reports phantom overflow.
      var k=Math.min(sr.width/vb.width, sr.height/vb.height);
      var ox=sr.left+(sr.width-vb.width*k)/2;
      var oy=sr.top+(sr.height-vb.height*k)/2;
      var box=function(el){
        var r=el.getBoundingClientRect();
        return {l:(r.left-ox)/k, t:(r.top-oy)/k,
                r:(r.right-ox)/k, b:(r.bottom-oy)/k};
      };
      var E=[], W=[];
      var rects=[], rs=svg.querySelectorAll('rect');
      for(var i=0;i<rs.length;i++){
        var el=rs[i];
        if(el.closest('defs')) continue;
        var q=box(el); q.w=q.r-q.l; q.h=q.b-q.t; q.a=q.w*q.h;
        if(q.w<2||q.h<2) continue;
        rects.push(q);
      }
      var texts=[], ts=svg.querySelectorAll('text');
      for(var j=0;j<ts.length;j++){
        var t=ts[j];
        if(t.closest('defs')) continue;
        var s=(t.textContent||'').replace(/\s+/g,' ').trim();
        if(!s) continue;
        var bb=box(t); bb.w=bb.r-bb.l; bb.h=bb.b-bb.t;
        if(bb.w<1||bb.h<1) continue;
        texts.push({s:s.slice(0,26), b:bb});
      }
      if(sr.left!==sr.left) continue;

      /* E1 文字超框 */
      for(var a=0;a<texts.length;a++){
        var tb=texts[a].b, cx=(tb.l+tb.r)/2, cy=(tb.t+tb.b)/2, host=null;
        for(var c=0;c<rects.length;c++){
          var R=rects[c];
          if(cx<R.l||cx>R.r||cy<R.t||cy>R.b) continue;
          if(R.w < tb.w*0.55) continue;
          if(!host || R.a<host.a) host=R;
        }
        if(!host) continue;
        var pad=3;
        var ox=Math.max(host.l+pad-tb.l, tb.r-(host.r-pad), 0);
        var oy=Math.max(host.t+pad-tb.t, tb.b-(host.b-pad), 0);
        if(ox>1.5||oy>1.5){
          E.push({k:'E1',msg:'文字超框 \u300c'+texts[a].s+'\u300d',
                  over:'超出 '+(ox>oy?r1(ox)+'px 横向':r1(oy)+'px 纵向'),
                  where:'框 '+r1(host.l)+','+r1(host.t)+' '+r1(host.w)+'x'+r1(host.h)});
        }
      }
      /* E2 出画布 */
      for(var d=0;d<texts.length;d++){
        var g=texts[d].b;
        if(g.l<-1||g.t<-1||g.r>vb.width+1||g.b>vb.height+1){
          E.push({k:'E2',msg:'文字出画布 \u300c'+texts[d].s+'\u300d',
                  over:'viewBox '+r1(vb.width)+'x'+r1(vb.height),
                  where:'x '+r1(g.l)+'..'+r1(g.r)+' y '+r1(g.t)+'..'+r1(g.b)});
        }
      }
      /* W3 文字重叠 */
      for(var e=0;e<texts.length;e++){
        for(var f=e+1;f<texts.length;f++){
          var A=texts[e].b, B=texts[f].b;
          var ix=Math.min(A.r,B.r)-Math.max(A.l,B.l);
          var iy=Math.min(A.b,B.b)-Math.max(A.t,B.t);
          if(ix<=0||iy<=0) continue;
          var ar=ix*iy, mn=Math.min(A.w*A.h,B.w*B.h);
          if(mn>0 && ar/mn>0.25){
            W.push({k:'W3',msg:'文字重叠 \u300c'+texts[e].s+'\u300d / \u300c'+texts[f].s+'\u300d',
                    over:'重叠 '+(r1(ar/mn*100))+'%', where:'y '+r1(A.t)+' / '+r1(B.t)});
          }
        }
      }
      /* W1 W2 近差未对齐 */
      function inside(a,b){ return a.l>=b.l-0.6&&a.r<=b.r+0.6&&a.t>=b.t-0.6&&a.b<=b.b+0.6; }
      for(var p=0;p<rects.length;p++){
        var X=rects[p];
        if(X.w<110||X.h<18) continue;
        for(var q2=p+1;q2<rects.length;q2++){
          var Y=rects[q2];
          if(Y.w<110||Y.h<18) continue;
          if(inside(X,Y)||inside(Y,X)) continue;
          var ovY=(Math.min(X.b,Y.b)-Math.max(X.t,Y.t))/Math.min(X.h,Y.h);
          var ovX=(Math.min(X.r,Y.r)-Math.max(X.l,Y.l))/Math.min(X.w,Y.w);
          var dy=Math.abs(X.t-Y.t), dx=Math.abs(X.l-Y.l);
          var dh=Math.abs(X.h-Y.h), dw=Math.abs(X.w-Y.w);
          function pair(a,b){ return [r1(a),r1(b)].sort(function(m,n){return m-n;}).join(' / '); }
          if(ovY>0.6 && dy>=1.5 && dy<14){
            W.push({k:'W1',msg:'同排未对齐',over:'顶边差 '+r1(dy)+'px',
                    where:'y '+pair(X.t,Y.t)});
          } else if(ovY>0.6 && dy<1.5 && dh>=1.5 && dh<12){
            W.push({k:'W1',msg:'同排高度不一',over:'高度差 '+r1(dh)+'px',
                    where:'h '+pair(X.h,Y.h)});
          }
          if(ovX>0.6 && dx>=1.5 && dx<14){
            W.push({k:'W2',msg:'同列未对齐',over:'左边差 '+r1(dx)+'px',
                    where:'x '+pair(X.l,Y.l)});
          } else if(ovX>0.6 && dx<1.5 && dw>=1.5 && dw<12){
            W.push({k:'W2',msg:'同列宽度不一',over:'宽度差 '+r1(dw)+'px',
                    where:'w '+pair(X.w,Y.w)});
          }
        }
      }
      function dedupe(list,cap){
        var seen={}, out=[];
        for(var z=0;z<list.length;z++){
          var key=list[z].k+'|'+list[z].where;
          if(seen[key]) continue;
          seen[key]=1; out.push(list[z]);
          if(out.length>=cap) break;
        }
        return {shown:out,total:list.length};
      }
      var de=dedupe(E,10), dw=dedupe(W,8);
      out.figures.push({
        index:si+1,
        label:(svg.getAttribute('aria-label')||'').slice(0,40),
        vb:[Math.round(vb.width),Math.round(vb.height)],
        boxes:rects.length, texts:texts.length,
        errors:de.shown, nerrors:de.total,
        warnings:dw.shown, nwarnings:dw.total
      });
      out.errors+=de.total; out.warnings+=dw.total;
    }
    var pre=document.createElement('pre');
    pre.id='__figcheck__';
    pre.textContent=JSON.stringify(out).replace(/</g,'\\u003c');
    document.body.appendChild(pre);
  }
  if(document.fonts && document.fonts.ready){ document.fonts.ready.then(run); }
  else { run(); }
})();
</script>
"""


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
        "no Chrome/Chromium found. Pass --chrome /path/to/binary.\n"
        "Without a browser, check alignment by hand against the grid rule in diagrams.md."
    )


def probe(chrome, path, width, height, legacy, no_sandbox):
    src = os.path.abspath(path)
    workdir = os.path.dirname(src)
    # Copy beside the original so relative CSS/SVG refs keep resolving.
    fd, tmp = tempfile.mkstemp(prefix=".figcheck-", suffix=".html", dir=workdir)
    os.close(fd)
    try:
        with open(src, "r", encoding="utf-8") as f:
            doc = f.read()
        if "</body>" in doc:
            doc = doc.replace("</body>", PROBE + "</body>", 1)
        else:
            doc += PROBE
        with open(tmp, "w", encoding="utf-8") as f:
            f.write(doc)

        profile = tempfile.mkdtemp(prefix="figcheck-chrome-")
        cmd = [
            chrome,
            "--headless" if legacy else "--headless=new",
            "--disable-gpu",
            "--disable-dev-shm-usage",
            "--hide-scrollbars",
            "--no-first-run",
            "--no-default-browser-check",
            "--allow-file-access-from-files",
            "--user-data-dir=%s" % profile,
            "--window-size=%d,%d" % (width, height),
            "--virtual-time-budget=3000",
            "--dump-dom",
            "file://%s" % tmp,
        ]
        if no_sandbox:
            cmd.insert(2, "--no-sandbox")
        try:
            proc = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL,
                                  timeout=120)
        finally:
            shutil.rmtree(profile, ignore_errors=True)
        dom = proc.stdout.decode("utf-8", "replace")
        m = re.search(r'<pre id="__figcheck__">(.*?)</pre>', dom, re.S)
        if not m:
            raise SystemExit("probe did not run for %s (page error or no <body>)" % path)
        return json.loads(html.unescape(m.group(1)))
    finally:
        try:
            os.remove(tmp)
        except OSError:
            pass


def report(name, data):
    if not data["figures"]:
        print("  %s: no <svg> found" % name)
        return 0, 0
    bad = 0
    head = "  %s  (%d 张图, %d 处错误, %d 处警告)" % (
        name, len(data["figures"]), data["errors"], data["warnings"])
    print(head)
    for fig in data["figures"]:
        if not fig["nerrors"] and not fig["nwarnings"]:
            continue
        tag = "图%d %sx%s" % (fig["index"], fig["vb"][0], fig["vb"][1])
        if fig["label"]:
            tag += " · " + fig["label"]
        print("    %s  [%d 框 / %d 文字]" % (tag, fig["boxes"], fig["texts"]))
        for e in fig["errors"]:
            print("      x %s  %s  (%s)" % (e["msg"], e["over"], e["where"]))
        for w in fig["warnings"]:
            print("      ! %s  %s  (%s)" % (w["msg"], w["over"], w["where"]))
        hidden = (fig["nerrors"] - len(fig["errors"])) + (fig["nwarnings"] - len(fig["warnings"]))
        if hidden > 0:
            print("      … 另 %d 处同类问题未列出" % hidden)
    bad = data["errors"]
    return bad, data["warnings"]


def main():
    ap = argparse.ArgumentParser(description="Check inline-SVG layouts for overflow and misalignment")
    ap.add_argument("html", nargs="?", help="single html file")
    ap.add_argument("--all", metavar="DIR", help="every *.html in DIR")
    ap.add_argument("--width", type=int, default=1400, help="viewport width (posters: 1080)")
    ap.add_argument("--height", type=int, default=2400, help="viewport height")
    ap.add_argument("--chrome", help="path to Chrome binary")
    ap.add_argument("--strict", action="store_true", help="warnings also exit 1")
    ap.add_argument("--legacy-headless", action="store_true")
    ap.add_argument("--keep-sandbox", action="store_true")
    args = ap.parse_args()

    if not args.all and not args.html:
        ap.error("give a file, or use --all DIR")

    if args.all:
        d = os.path.abspath(args.all)
        files = [os.path.join(d, n) for n in sorted(os.listdir(d)) if n.lower().endswith(".html")]
        if not files:
            raise SystemExit("no .html in %s" % d)
    else:
        files = [args.html]

    chrome = find_chrome(args.chrome)
    print("chrome: %s   viewport: %dx%d" % (chrome, args.width, args.height))
    tot_e = tot_w = 0
    for f in files:
        data = probe(chrome, f, args.width, args.height,
                     args.legacy_headless, not args.keep_sandbox)
        e, w = report(os.path.basename(f), data)
        tot_e += e
        tot_w += w
        print("")

    print("总计 %d 处错误, %d 处警告" % (tot_e, tot_w))
    if tot_e:
        print("\n错误必须清零。常见修法见 diagrams.md「落笔前的三个数」:")
        print("  - 文字超框：字数×字号 > 框内宽，拆两行或删字，不要缩字号")
        print("  - 框线不齐：同排 top/height、同列 left/width 必须逐字相同，回栅格重算坐标")
        sys.exit(1)
    if tot_w and args.strict:
        print("\n--strict：警告视为失败。确认每条警告是有意为之，否则按栅格重排。")
        sys.exit(1)
    if tot_w:
        print("警告不阻断交付，但每条都要能说出为什么。说不出的就是没对齐。")


if __name__ == "__main__":
    main()
