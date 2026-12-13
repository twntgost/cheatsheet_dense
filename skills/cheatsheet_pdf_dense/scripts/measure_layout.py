#!/usr/bin/env python3
"""measure_layout.py — 用 Chrome DOM 量 .col 或 body 的 scrollHeight/clientHeight。
依赖: Chrome；无需 puppeteer。
"""
import argparse, json, re, subprocess, sys, tempfile, os

JS = r'''
<script>
window.addEventListener('load', function(){
  function m(el){ var r=el.getBoundingClientRect(); return {
    scrollW:el.scrollWidth, clientW:el.clientWidth,
    scrollH:el.scrollHeight, clientH:el.clientHeight,
    used: Math.round(r.height)
  };}
  var cols=[].slice.call(document.querySelectorAll('.col'));
  var out={cols:cols.map(m), body:m(document.body)};
  var pre=document.createElement('pre'); pre.id='measure';
  pre.textContent=JSON.stringify(out);
  document.body.innerHTML=''; document.body.appendChild(pre);
});
</script>
'''

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("html")
    ap.add_argument("--chrome", default=os.environ.get("CHROME", "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"))
    ap.add_argument("--width", type=int, default=1123)
    ap.add_argument("--height", type=int, default=794)
    a = ap.parse_args()
    html = open(a.html, encoding="utf-8").read()
    html = html.replace("</body>", JS + "</body>")
    fd, path = tempfile.mkstemp(suffix=".html"); os.close(fd)
    open(path, "w", encoding="utf-8").write(html)
    profile = tempfile.mkdtemp(prefix="chrome-profile-")
    cmd = [a.chrome, "--headless", "--disable-gpu", "--no-sandbox",
           "--no-first-run", "--disable-dev-shm-usage",
           f"--user-data-dir={profile}",
           f"--window-size={a.width},{a.height}", "--virtual-time-budget=8000",
           "--dump-dom", "file://" + path]
    try:
        dom = subprocess.check_output(cmd, stderr=subprocess.PIPE, text=True)
    except subprocess.CalledProcessError as e:
        sys.exit("chrome failed: " + (e.stderr or "")[-500:])
    m = re.search(r'<pre id="measure">(.*?)</pre>', dom, re.S)
    if not m:
        sys.exit("measure not found; check page load")
    data = json.loads(m.group(1).replace("&quot;", '"'))
    bad = 0
    real = [(i, c) for i, c in enumerate(data["cols"]) if c["clientW"] > 0]
    for i, c in real:
        over = c["scrollH"] > c["clientH"] + 1 or c["scrollW"] > c["clientW"] + 1
        bad += over
        print(f"col{i}: {c['scrollH']}/{c['clientH']}h {c['scrollW']}/{c['clientW']}w {'OVERFLOW' if over else ''}")
    if not real:
        print("no .col boxes (continuous flow); use check_pdf.py for page count, inspect PDF for fill")
    b = data["body"]
    print(f"body: {b['scrollH']}h {b['scrollW']}w")
    if bad: sys.exit(2)

if __name__ == "__main__":
    main()
