"""Shadow play pictures on the Mac (python playwright + Chrome): shoot.py page.html outdir frames [fps] [from seconds] [query, e.g. play=moon]"""
import sys,os,base64
from playwright.sync_api import sync_playwright
p,o=sys.argv[1:3];n=int(sys.argv[3]);fps=float(sys.argv[4]) if len(sys.argv)>4 else 24.;t0=float(sys.argv[5]) if len(sys.argv)>5 else 0.;q=sys.argv[6] if len(sys.argv)>6 else '';os.makedirs(o,exist_ok=True);C='/Applications/Google Chrome.app/Contents/MacOS/Google Chrome'
with sync_playwright() as w:
    b=w.chromium.launch(**({'executable_path':C} if os.path.exists(C) else {}));g=b.new_page();g.goto('file://'+os.path.abspath(p)+('?'+q if q else ''))
    for i in range(n):open(f'{o}/{i+1:04d}.png','wb').write(base64.b64decode(g.evaluate("t=>{draw(t);return document.getElementById('c').toDataURL('image/png')}",t0+i/fps).split(',')[1]))
    b.close()
print(o,n)
