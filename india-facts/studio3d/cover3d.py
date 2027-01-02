"""Lettering on cover art, on the Mac: cover3d.py <art.jpg> <out.jpg> <top px> <size px> "white line" "*key line" ...  Poppins ExtraBold, one key colour, soft shadow only."""
import sys,os,base64,subprocess
R='/Users/vikasbanjare/Downloads/zinda-naksha-uploader/render/';art,out,top,size=sys.argv[1],sys.argv[2],int(sys.argv[3]),int(sys.argv[4]);L=sys.argv[5:];d=R+'build/fonts/poppins'
if not os.path.isdir(d):os.makedirs(d);subprocess.run(f"curl -sfL https://registry.npmjs.org/@fontsource/poppins/-/poppins-6.0.0.tgz | tar xz -C '{d}' --strip-components 1",shell=True,check=True)
b=lambda f:base64.b64encode(open(f,'rb').read()).decode();key=os.environ.get('KEY','#ffb629')
face=''.join(f"@font-face{{font-family:P;font-weight:800;src:url(data:font/woff2;base64,{b(d+'/files/poppins-'+n+'-800-normal.woff2')});unicode-range:{u}}}" for n,u in(('devanagari','U+0900-097F,U+200C-200D'),('latin','U+0000-00FF,U+2000-206F')))
H=f"<meta charset=utf8><style>{face}body{{margin:0;width:1080px;height:1920px;background:url(data:image/jpeg;base64,{b(art)}) center/cover}}div{{position:absolute;left:84px;font:800 {size}px/1 P;color:#fff;letter-spacing:-.01em;white-space:nowrap;text-shadow:0 6px 34px rgba(0,14,24,.55)}}</style>"
y=top
for l in L:  # "170:white line" "*330+60:key line" (size + extra space above)
    k=l[0]=='*';l=l.lstrip('*');z=size
    a,_,b_=l.partition(':');q=a.split('+')
    if b_ and all(x.isdigit() for x in q):z,l=int(q[0]),b_;y+=int(q[1]) if len(q)>1 else 0
    H+=f"<div style='top:{y}px;font-size:{z}px;{'color:'+key if k else ''}'>{l}</div>";y+=int(z*1.06)
from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    g=p.chromium.launch(executable_path='/Applications/Google Chrome.app/Contents/MacOS/Google Chrome').new_page(viewport=dict(width=1080,height=1920));g.set_content(H);g.evaluate("document.fonts.ready");g.wait_for_timeout(600)
    print([g.evaluate("i=>{const r=document.querySelectorAll('div')[i];const q=document.createRange();q.selectNodeContents(r);const b=q.getBoundingClientRect();return [b.left|0,b.right|0,b.top|0,b.bottom|0]}",i) for i in range(len(L))]);g.screenshot(path=out,type='jpeg',quality=94);sys.stdout.flush();os._exit(0)
