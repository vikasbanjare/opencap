"""Builds the India Shadow Tales identity. Run from india-facts: python3 brand/ist/build.py"""
import os,math
from fontTools.ttLib import TTFont
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
from fontTools.pens.boundsPen import BoundsPen
from fontTools.pens.recordingPen import DecomposingRecordingPen
from playwright.sync_api import sync_playwright
OUT='brand/ist/';INK,LIGHT,GOLD,IVORY='#170F2A','#F6CF8A','#E2B661','#FFF6E2'
FACE='M190 170 L338 176 C341 196 342 208 346 219 C352 236 374 258 385 273 C390 281 384 289 373 290 L354 291 C351 297 353 301 359 304 C367 308 366 316 358 319 C365 323 364 332 357 336 C351 340 354 348 352 359 C348 382 328 392 302 388 C304 402 312 412 330 420 C384 438 428 470 446 540 L52 540 C62 474 100 438 154 420 C184 408 192 388 188 360 C172 320 172 230 190 170 Z'
TURBAN='M176 222 C122 214 92 176 104 132 C116 86 170 56 236 52 C308 48 364 82 374 128 C380 160 368 188 348 206 C298 186 228 194 176 222 Z'
TAIL='M182 206 C146 232 126 278 132 340 C134 362 124 380 106 396 C142 402 174 384 182 354 C190 318 184 262 204 218 Z'
PLUME='M296 70 C284 36 300 8 334 -6 C328 18 348 28 342 56 C338 70 328 80 314 82 Z'
def teller(ink,light,beads=True):
    dots=''.join(f'<circle cx="{x}" cy="{y}" r="6.5"/>' for x,y in((150,462),(184,481),(222,493),(262,497),(302,491),(338,477)))
    return f'''<path fill="{ink}" d="{TAIL} {FACE}"/><path fill="{ink}" d="{TURBAN}"/><path fill="{ink}" d="{PLUME}"/>
<g fill="none" stroke="{light}" stroke-width="10" stroke-linecap="round"><path d="M126 180 C166 128 242 102 336 98"/><path d="M160 206 C206 164 276 146 362 150"/><path d="M250 217 C276 198 310 196 332 207" stroke-width="8"/></g>
<path fill="{light}" d="M254 249 C274 218 320 216 344 243 C322 268 280 272 254 249 Z"/><circle cx="309" cy="242" r="14" fill="{ink}"/>
<path fill="{light}" d="M352 311 C338 290 308 288 294 306 C282 322 262 322 252 298 C240 332 266 356 296 346 C318 338 326 318 352 311 Z"/>
<circle cx="214" cy="322" r="15" fill="none" stroke="{light}" stroke-width="9"/><g fill="{light}">{dots if beads else ""}</g>'''
font=TTFont('node_modules/@fontsource/rozha-one/files/rozha-one-latin-400-normal.woff2');gs=font.getGlyphSet();cm=font.getBestCmap();UPM=font['head'].unitsPerEm
def lettering(text,x,y,size,ink,flame,track=0):
    """Rozha One outlines; the dot of every i becomes a small lamp flame."""
    k=size/UPM;o=[];f=[]
    for ch in text:
        n=cm[ord(ch)]
        if ch=='i':x+=size*.045  # room for the flame
        rec=DecomposingRecordingPen(gs);gs[n].draw(rec);cons=[];cur=[]
        for op in rec.value:
            cur.append(op)
            if op[0] in('closePath','endPath'):cons.append(cur);cur=[]
        for c in cons:
            b=BoundsPen(gs)
            for op,a in c:getattr(b,op)(*a)
            if ch=='i' and b.bounds[1]>UPM*.45:
                cx=x+(b.bounds[0]+b.bounds[2])/2*k+size*.012;by=y-b.bounds[1]*k;h=(b.bounds[3]-b.bounds[1])*k*1.5
                f.append(f'M{cx+h*.06:.1f} {by-h:.1f} C{cx+h*.1:.1f} {by-h*.72:.1f} {cx+h*.37:.1f} {by-h*.6:.1f} {cx+h*.34:.1f} {by-h*.28:.1f} C{cx+h*.31:.1f} {by-h*.06:.1f} {cx+h*.14:.1f} {by:.1f} {cx:.1f} {by:.1f} C{cx-h*.2:.1f} {by:.1f} {cx-h*.34:.1f} {by-h*.12:.1f} {cx-h*.33:.1f} {by-h*.32:.1f} C{cx-h*.3:.1f} {by-h*.62:.1f} {cx-h*.02:.1f} {by-h*.68:.1f} {cx+h*.06:.1f} {by-h:.1f} Z')
            else:
                p=SVGPathPen(gs,ntos=lambda v:f'{v:.1f}');t=TransformPen(p,(k,0,0,-k,x,y))
                for op,a in c:getattr(t,op)(*a)
                o.append(p.getCommands())
        x+=gs[n].width*k+track
    return f'<path fill="{ink}" d="{" ".join(o)}"/><path fill="{flame}" d="{" ".join(f)}"/>',x-track
def width(t,s,tr=0):return lettering(t,0,0,s,'#000','#000',tr)[1]
def doc(w,h,body,vb=None):return f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="{vb or f"0 0 {w} {h}"}">{body}</svg>'
# the mark: light behind him, the shoulders melt into the dark
def mark(bg,light,ink,cid='m'):
    return f'<rect width="512" height="512" fill="{bg}"/><circle cx="256" cy="246" r="222" fill="{light}"/><g transform="translate(24 52) scale(.90)">{teller(ink,light,False)}</g>'
def badge(light,ink,cid):  # stands alone on any colour
    return f'<clipPath id="{cid}"><circle cx="256" cy="256" r="256"/></clipPath><g clip-path="url(#{cid})"><circle cx="256" cy="256" r="256" fill="{light}"/><g transform="translate(-4 45) scale(.98)">{teller(ink,light)}</g></g>'
def lock(ink,flame,light,stack=False):
    if stack:
        s=150;a=lettering('India',0,0,s,ink,flame)[1];b=width('Shadow Tales',s);W=max(a,b)
        return f'<g transform="translate({W/2-230:.0f} 0) scale(.898)">{badge(light,INK,"b1")}</g><g transform="translate(0 640)">{lettering("India",(W-a)/2,0,s,ink,flame)[0]}{lettering("Shadow Tales",(W-b)/2,140,s,ink,flame)[0]}</g>',W,810
    s=212;b=width('Shadow Tales',s)
    return f'<g transform="scale(.82)">{badge(light,INK if light!=INK else IVORY,"b2")}</g><g transform="translate(476 0)">{lettering("India",0,190,s,ink,flame)[0]}{lettering("Shadow Tales",0,378,s,ink,flame)[0]}</g>',476+b,420
files={}
files['avatar.svg']=doc(1024,1024,mark(INK,LIGHT,INK),'0 0 512 512')
files['mark.svg']=doc(1024,1024,badge(LIGHT,INK,'b0'),'0 0 512 512')
files['mark-black.svg']=doc(1024,1024,badge('#fff','#000','b0')+'<circle cx="256" cy="256" r="251" fill="none" stroke="#000" stroke-width="10"/>','0 0 512 512')
files['mark-white.svg']=doc(1024,1024,badge('#fff','#000','b0'),'0 0 512 512')
files['name.svg']=doc(round(width('Shadow Tales',212))+40,420,lettering('India',20,190,212,INK,'#A8481F')[0]+lettering('Shadow Tales',20,378,212,INK,'#A8481F')[0])
files['teller.svg']=doc(500,560,teller(INK,'#FBE3B0'),'0 -10 500 560')
for n,st in(('logo-wide',0),('logo-stacked',1)):
    for v,(i,f) in{'on-dark':(IVORY,GOLD),'on-light':(INK,'#C4842E')}.items():
        body,w,h=lock(i,f,LIGHT,st)
        files[f'{n}-{v}.svg']=doc(round(w+80),round(h+80),body,f'-40 -40 {w+80:.0f} {h+80:.0f}')
for n,s in files.items():open(OUT+n,'w').write(s)
if __name__=='__main__':
    with sync_playwright() as p:
        b=p.chromium.launch(executable_path='/opt/pw-browsers/chromium');g=b.new_page(viewport={'width':1024,'height':1024})
        for n in('avatar','mark'):
            g.set_content(f'<body style="margin:0;background:transparent">{files[n+".svg"]}');g.screenshot(path=f'{OUT}{n}.png',omit_background=True)
        im=lambda n,w:f'<img style="width:{w}px" src="data:image/svg+xml;base64,{__import__("base64").b64encode(files[n+".svg"].encode()).decode()}">'
        for n in('logo-wide-on-dark','logo-wide-on-light','logo-stacked-on-dark','logo-stacked-on-light'):
            sz=[int(v) for v in __import__('re').findall(r'(?:width|height)="(\d+)"',files[n+'.svg'])[:2]];g.set_viewport_size({'width':sz[0],'height':sz[1]});g.set_content(f'<body style="margin:0;background:transparent">{files[n+".svg"]}');g.screenshot(path=f'{OUT}{n}.png',omit_background=True)
        g.set_viewport_size({'width':1500,'height':1240})
        g.set_content(f'''<body style="margin:0"><div style="display:flex;background:#fff;padding:20px;gap:20px;align-items:center">{im("avatar",420)}<div style="border-radius:50%;overflow:hidden;width:200px;height:200px">{im("avatar",200)}</div>{im("mark",200)}{"".join(f'<span style="border-radius:50%;overflow:hidden;height:{s}px">{im("avatar",s)}</span>'+im("mark",s) for s in(64,32,16))}{im("mark-black",110)}<span style="background:#000;padding:8px">{im("mark-white",110)}</span></div>
        <div style="display:flex"><div style="background:{INK};padding:30px;width:690px">{im("logo-wide-on-dark",690)}</div><div style="background:#fff;padding:30px">{im("logo-wide-on-light",640)}</div></div>
        <div style="display:flex"><div style="background:{INK};padding:30px;width:690px;text-align:center">{im("logo-stacked-on-dark",330)}</div><div style="background:#fff;padding:30px;width:690px;text-align:center">{im("logo-stacked-on-light",330)}</div></div>''')
        g.screenshot(path='/tmp/claude-0/s/936878787453/scratchpad/sheet.png');b.close()
