"""India Shadow Tales identity. Traces the approved puppet drawings into vectors, cleans them, sets the name, writes every file.
Run from india-facts: python3 brand/peacock/build.py   (needs fonttools brotli potracer opencv-python-headless playwright)"""
import cv2,numpy as np,potrace,math,base64,re
from fontTools.ttLib import TTFont
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
from playwright.sync_api import sync_playwright
OUT='brand/peacock/';RED,CREAM,GREEN,SUN='#D8412B','#FFF4DC','#0B5D4B','#FFB21E'
S=4
def trace(name,box,clear=(),cut=(),plug=0,keep=1500):
    im=cv2.imread(f'{OUT}src/{name}.jpg');x0,y0,x1,y1=box
    b=cv2.GaussianBlur(cv2.resize(im[y0:y1,x0:x1,0],None,fx=S,fy=S,interpolation=cv2.INTER_CUBIC),(0,0),2.2)
    m=(b>135).astype(np.uint8)
    for a,c,d,e in clear:m[max(0,int((c-y0)*S)):int((e-y0)*S),max(0,int((a-x0)*S)):int((d-x0)*S)]=0
    for poly in cut:cv2.fillPoly(m,[np.int32([[(a-x0)*S,(c-y0)*S] for a,c in poly])],0)
    n,l,st,_=cv2.connectedComponentsWithStats(m)   # keep only the puppet
    for i in range(1,n):
        if st[i,4]<keep*S:m[l==i]=0
    if plug:                                       # close the uneven holes; even ones are punched below
        n,l,st,_=cv2.connectedComponentsWithStats(1-m)
        for i in range(1,n):
            if st[i,4]<400*S*S and st[i,0]/S+x0>plug:m[l==i]=1
    ys,xs=np.where(m);d=''
    for c in potrace.Bitmap(m==0).trace(turdsize=60,alphamax=1.15,opttolerance=.6):
        p=lambda q:f'{q.x/S+x0:.2f} {q.y/S+y0:.2f}'
        d+=f'M{p(c.start_point)}'
        for s in c.segments:d+=f'L{p(s.c)}L{p(s.end_point)}' if s.is_corner else f'C{p(s.c1)} {p(s.c2)} {p(s.end_point)}'
        d+='Z'
    return d,(xs.min()/S+x0,ys.min()/S+y0,xs.max()/S+x0,ys.max()/S+y0)
P={'peacock':trace('peacock',(120,110,700,640),clear=((205,619.5,275,640),(464,570,480,640)),plug=300),
 'rhino':trace('rhino-elephant',(40,120,500,400),clear=((165,373,180,400),(295,306,308,400)),cut=([(97,222),(94,188),(104,186),(120,207),(112,219)],[(388,372),(392,335),(399,303),(411,303),(407,372)])),
 'elephant':trace('rhino-elephant',(570,80,960,400),clear=((768,371,785,400),)),
 'tiger':trace('tiger',(50,150,490,372),clear=((230,350,250,372),(328,353.5,345,372)),keep=60),
 'temple':trace('temple-boat-peaks',(60,20,310,380),clear=((180,370,200,380),)),
 'boat':trace('temple-boat-peaks',(312,170,692,345),clear=((500,329.5,520,345),)),
 'peaks':trace('temple-boat-peaks',(670,140,1010,345),clear=((830,326,850,345),(660,215,692,260)),keep=300),
 'lion':trace('lion-gateway',(60,100,450,400),clear=((135,374,150,400),(262,360,274,400),(366,374,380,400))),
 'gateway':trace('lion-gateway',(570,40,960,384),clear=((758,240,774,384),))}
def holes():   # down the middle of the tail, growing with it
    o=[];ci,ri,co,ro=(437,343),162,(456,353),208
    for i in range(2,15):
        a=math.radians(-160+i*18.2);u=(math.cos(a),math.sin(a));dx,dy=ci[0]-co[0],ci[1]-co[1];B=dx*u[0]+dy*u[1]
        w=-B+math.sqrt(B*B-(dx*dx+dy*dy-ro*ro))-ri
        if w>17:o.append((ci[0]+u[0]*(ri+w/2),ci[1]+u[1]*(ri+w/2),min(10.5,w*.17)))
    return o
H=holes()
rod=lambda x,y,b,w=8:f'<rect x="{x-w/2:.1f}" y="{y:.1f}" width="{w}" height="{b-y:.1f}"/>'
def peacock(ink,bg,bottom=800):
    dots=''.join(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r:.1f}"/>' for x,y,r in H)
    return f'<g fill="{ink}">{rod(237,617,bottom)}{rod(471.5,560,bottom)}<path fill-rule="evenodd" d="{P["peacock"][0]}"/></g><g fill="{bg}">{dots}</g>'
font=TTFont('node_modules/@fontsource/archivo-black/files/archivo-black-latin-400-normal.woff2');gs=font.getGlyphSet();cm=font.getBestCmap();U=font['head'].unitsPerEm
def text(t,x,y,s,tr=-.012):
    k=s/U;o=[]
    for ch in t:
        n=cm[ord(ch)];p=SVGPathPen(gs,ntos=lambda v:f'{v:.1f}');gs[n].draw(TransformPen(p,(k,0,0,-k,x,y)));o.append(p.getCommands());x+=gs[n].width*k+tr*s
    return ' '.join(o),x-tr*s
def name(lines,x,y,s,lead,face,shade,depth=.085):
    W=max(text(l,0,0,s)[1] for l in lines);d=' '.join(text(l,x,y+i*lead*s,s)[0] for i,l in enumerate(lines));n=int(depth*s)
    return ''.join(f'<path fill="{shade}" transform="translate({j} {j})" d="{d}"/>' for j in range(n,0,-1))+f'<path fill="{face}" d="{d}"/>',W+n
def doc(w,h,body,vb=None):return f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="{vb or f"0 0 {w} {h}"}">{body}</svg>'
def badge(ink,bg,cid,square=False):
    sh='<rect width="512" height="512"' if square else '<circle cx="256" cy="256" r="256"'
    return f'<clipPath id="{cid}">{sh}/></clipPath>{sh} fill="{bg}"/><g clip-path="url(#{cid})"><g transform="translate(-47.5 -40) scale(.755)">{peacock(ink,bg)}</g></g>'
B='0 0 512 512'
F={'avatar.svg':doc(1024,1024,badge(CREAM,RED,'a',True),B),'mark.svg':doc(1024,1024,badge(CREAM,RED,'a'),B),'mark-green.svg':doc(1024,1024,badge(CREAM,GREEN,'a'),B),
 'mark-black.svg':doc(1024,1024,badge('#fff','#000','a'),B),'mark-white.svg':doc(1024,1024,badge('#000','#fff','a'),B)}
for v,(a,b) in{'on-light':(RED,GREEN),'on-red':(CREAM,GREEN)}.items():
    n,w=name(['INDIA','SHADOW','TALES'],560,176,168,.92,a,b);W=round(600+w)
    F[f'logo-wide-{v}.svg']=doc(W,560,f'<g transform="translate(20 24)">{badge(CREAM,RED if v=="on-light" else GREEN,"c")}</g>{n}')
def puppet(k,cx,foot,h,rods,bottom,ink=CREAM):   # rods: (offset as share of width, how far up it is fixed)
    d,(x0,y0,x1,y1)=P[k];s=h/(y1-y0)
    r=''.join(rod(cx+a*(x1-x0)*s,foot-t*h,bottom,6) for a,t in rods)
    return f'<g fill="{ink}">{r}<path fill-rule="evenodd" transform="translate({cx-(x0+x1)/2*s:.1f} {foot-y1*s:.1f}) scale({s:.4f})" d="{d}"/></g>'
def banner():
    b=f'<rect width="2560" height="1440" fill="{RED}"/>'
    # north, north-east, centre and east | west, south, south: one clean row
    for k,cx,f,h,r in[('peaks',118,820,112,((0,.1),)),('rhino',330,832,112,((-.24,.02),(.05,.4))),('tiger',556,826,90,((-.07,.05),(.17,.03))),
      ('gateway',2016,832,170,((-.33,.05),(.33,.05))),('elephant',2238,832,168,((.03,.03),)),('temple',2452,832,236,((0,.05),))]:b+=puppet(k,cx,f,h,r,1100)
    s=.62;b+=f'<g transform="translate({676-147*s:.1f} {562-137*s:.1f}) scale({s})">{peacock(CREAM,RED,1200)}</g>'
    b+=name(['INDIA','SHADOW TALES'],1034,650,94,.97,CREAM,GREEN)[0]
    return doc(2560,1440,b+f'<rect y="1000" width="2560" height="440" fill="{GREEN}"/>'+''.join(f'<circle cx="{40+i*80}" cy="1040" r="9" fill="{SUN}"/>' for i in range(32)))
F['banner-art.svg']=banner()
F['pattern.svg']=doc(1600,400,f'<rect width="1600" height="400" fill="{GREEN}"/>'+''.join(puppet(k,100+i*200,300,h,((0,.3),),400) for i,(k,h) in enumerate((('peaks',90),('rhino',105),('lion',115),('gateway',150),('tiger',90),('boat',80),('elephant',125),('temple',200)))))
if __name__=='__main__':
    for n,s in F.items():open(OUT+n,'w').write(s)
    fb=base64.b64encode(open('node_modules/@fontsource/baloo-2/files/baloo-2-devanagari-800-normal.woff2','rb').read()).decode()
    css=f'<style>@font-face{{font-family:B;src:url(data:font/woff2;base64,{fb})}}body{{margin:0;background:transparent}}</style>'
    with sync_playwright() as p:
        b=p.chromium.launch(executable_path='/opt/pw-browsers/chromium');g=b.new_page()
        def shot(html,w,h,path):g.set_viewport_size({'width':w,'height':h});g.set_content(css+html);g.wait_for_timeout(250);g.screenshot(path=path,omit_background=True)
        for n in F:
            if n!='banner-art.svg':w,h=map(int,re.findall(r'(?:width|height)="(\d+)"',F[n])[:2]);shot(F[n],w,h,OUT+n.replace('.svg','.png'))
        shot(F['banner-art.svg']+f'<div style="position:absolute;left:1036px;top:772px;font:50px/60px B;color:{CREAM};white-space:nowrap">हर राज्य की एक अनसुनी कहानी</div>',2560,1440,OUT+'banner.png');b.close()
