"""One-page brand guide. Run after build.py."""
import base64
from playwright.sync_api import sync_playwright
b=lambda p,t='png':f'data:image/{t};base64,'+base64.b64encode(open(p,'rb').read()).decode()
f=lambda p:'data:font/woff2;base64,'+base64.b64encode(open('node_modules/@fontsource/'+p,'rb').read()).decode()
I=lambda n:b(f'brand/peacock/{n}.png');circ=lambda s:f'<img src="{I("mark")}" style="width:{s}px">'
C=[('#D8412B','Tomato','Main colour, 60%'),('#FFF4DC','Cream','Puppets and text, 25%'),('#0B5D4B','Peacock green','Letter shadow, stage, 12%'),('#FFB21E','Marigold','Small dots only, 3%')]
H=f'''<style>@font-face{{font-family:A;src:url({f("archivo-black/files/archivo-black-latin-400-normal.woff2")})}}@font-face{{font-family:B;font-weight:800;src:url({f("baloo-2/files/baloo-2-latin-800-normal.woff2")});unicode-range:U+0-FF,U+2000-206F}}@font-face{{font-family:B;font-weight:800;src:url({f("baloo-2/files/baloo-2-devanagari-800-normal.woff2")});unicode-range:U+900-97F,U+200C-200D}}
body{{margin:0;width:1600px;background:#fff;color:#1d1d1d;font:800 23px/1.4 B}}section{{padding:44px 60px;border-bottom:2px solid #eee}}h2{{font:30px A;color:#D8412B;margin:0 0 22px}}.r{{display:flex;gap:36px;align-items:center}}.g{{color:#666}}</style>
<img src="{I("banner")}" style="width:1600px;height:265px;object-fit:cover;object-position:50% 49.8%;display:block">
<section><h2>THE IDEA</h2>A peacock, the national bird, as a shadow puppet on sticks. Its tail curls into the circle of light behind every shadow play. It belongs to the whole country, so no single state owns the logo.</section>
<section><h2>LOGO</h2><div class=r><img src="{I("logo-wide-on-light")}" style="height:190px"><div style="background:#D8412B;padding:18px"><img src="{I("logo-wide-on-red")}" style="height:154px;display:block"></div>{"".join(f'<img src="{I(n)}" style="width:104px;box-sizing:border-box;{x}">' for n,x in(("mark-green",""),("mark-black",""),("mark-white","background:#000;padding:8px")))}</div></section>
<section><h2>SMALL SIZES</h2><div class=r>{"".join(circ(s) for s in(160,96,64,48,32,24))}<span class=g>Keep a clear space of one peacock head on every side. Below 24 px use the picture alone, never the name.</span></div></section>
<section><h2>COLOURS</h2><div class=r>{"".join(f'<div style="width:340px"><div style="height:120px;background:{h};border:1px solid #ddd"></div>{n} <span class=g>{h}<br>{u}</span></div>' for h,n,u in C)}</div></section>
<section><h2>LETTERS</h2><div class=r><div style="font:64px A;color:#D8412B;width:640px">SHADOW TALES<div class=g style="font:800 22px B">Archivo Black: the name and English headings</div></div><div style="font-size:52px;color:#0B5D4B">हर राज्य की एक अनसुनी कहानी<div class=g style="font-size:22px">Baloo 2: Hindi lines and captions</div></div></div></section>
<section style="padding-bottom:0"><h2>THE PUPPET FAMILY</h2>Mountains for the north, rhino for the north-east, tiger for the east, lion and Gateway for the west, houseboat, elephant and temple for the south.<img src="{I("pattern")}" style="width:1480px;display:block;margin-top:22px"></section>
<section><h2>NEVER</h2>No gradients or glow. No navy and gold. No turban, camel or other single-region symbol as the logo. Do not stretch, tilt or recolour the peacock.</section>'''
with sync_playwright() as p:
    x=p.chromium.launch(executable_path='/opt/pw-browsers/chromium');g=x.new_page(viewport={'width':1600,'height':900});g.set_content(H);g.wait_for_timeout(500);g.screenshot(path='brand/peacock/brand-guide.png',full_page=True);x.close()
