"""Two hands, thumbs linked: the bird every child makes on a wall. One flat shape, gaps are real light."""
import math
def taper(p0,p1,p2,r0,r1,m=1,n=16):
    """A finger: quadratic curve with a radius that narrows to a round tip."""
    L=[];R=[]
    for i in range(n+1):
        t=i/n;x,y=[(1-t)**2*a+2*t*(1-t)*b+t*t*c for a,b,c in zip(p0,p1,p2)]
        dx,dy=[2*(1-t)*(b-a)+2*t*(c-b) for a,b,c in zip(p0,p1,p2)];h=math.hypot(dx,dy);r=r0+(r1-r0)*t+2.2*math.sin(t*math.pi*2.0+.6)*(1-t)
        L.append((x-dy/h*r,y+dx/h*r));R.append((x+dy/h*r,y-dx/h*r))
    f=lambda p:f'{p[0] if m>0 else 512-p[0]:.1f} {p[1]:.1f}'
    return 'M'+' L'.join(map(f,L))+f' A{r1:.1f} {r1:.1f} 0 0 {0 if m>0 else 1} {f(R[-1])} L'+' L'.join(map(f,R[::-1]))+' Z'
F=(((300,344),(396,350),(440,318),22,16),((300,316),(418,314),(480,254),24,17),((296,292),(420,272),(490,186),25,17.5),((290,276),(392,230),(458,118),25,17.5))
def bird(ink,gap,w=8):
    s=f'stroke="{gap}" stroke-width="{w}" stroke-linejoin="round" paint-order="stroke"';o=''
    for m in(1,-1):
        X=lambda x:x if m>0 else 512-x
        for a,b,c,r0,r1 in F:o+=f'<path d="{taper(a,b,c,r0,r1,m)}" fill="{ink}" {s}/>'
        o+=f'<path fill="{ink}" d="M{X(256)} 262 C{X(270)} 226 {X(300)} 214 {X(322)} 232 C{X(350)} 262 {X(358)} 312 {X(346)} 350 C{X(334)} 388 {X(312)} 404 {X(312)} 446 C{X(312)} 480 {X(318)} 520 {X(322)} 560 L{X(262)} 560 C{X(262)} 500 {X(263)} 450 {X(256)} 408 Z"/>'
    # one thumb lifts as neck, head and beak; the tip of the other shows behind it
    o+=f'<circle cx="222" cy="262" r="19" fill="{ink}" {s}/>'
    o+=f'<path fill="{ink}" {s} d="M218 352 C210 312 230 272 234 228 C230 176 254 146 288 146 C309 146 325 158 331 175 L370 193 C356 205 336 208 318 206 C299 209 293 228 291 250 C289 304 272 342 248 362 C236 370 220 366 218 352 Z"/>'
    o+=f'<circle cx="295" cy="176" r="8" fill="{gap}"/>'
    return o
