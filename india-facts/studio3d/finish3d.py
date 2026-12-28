"""Finish a 3D film on the Mac: rendered shots -> captions, titles, sound, encode, checks.
.venv/bin/python render/finish3d.py <episode> <folder of shot folders> [look t1 t2 ...]   (look = only stills with captions, times in final seconds)"""
import time,sys,os,glob,json,subprocess,shutil,threading,http.server,functools,base64
R='/Users/vikasbanjare/Downloads/zinda-naksha-uploader/render/';W=R+'build/india-facts/';ep,kf=sys.argv[1:3];look=[float(x) for x in sys.argv[4:]] if len(sys.argv)>3 else None
def sync():
    os.makedirs(R+'build',exist_ok=True);t=R+'build/src.tgz';subprocess.run('gh api repos/vikasbanjare/opencap/tarball/claude/bold-brahmagupta-nkt070 > '+t,shell=True,check=True)
    tmp=R+'build/tmp';shutil.rmtree(tmp,ignore_errors=True);os.makedirs(tmp);subprocess.run(['tar','xzf',t,'-C',tmp,'--strip-components','1'],check=True)
    os.makedirs(W,exist_ok=True)
    for d in('engine','episodes'):shutil.rmtree(W+d,ignore_errors=True);shutil.move(tmp+'/india-facts/'+d,W+d)
    for f in('covers.json','publish.json'):shutil.copy(tmp+'/india-facts/'+f,W+f)
    shutil.rmtree(tmp)
    for p,v in(('@fontsource/baloo-2','5.3.1'),('@fontsource/rozha-one','5.3.1'),('@svg-maps/india','2.0.0')):
        d=W+'node_modules/'+p
        if not os.path.isdir(d):os.makedirs(d);u=f"https://registry.npmjs.org/{p}/-/{p.split('/')[1]}-{v}.tgz";subprocess.run(f"curl -sfL '{u}' | tar xz -C '{d}' --strip-components 1",shell=True,check=True)
    b=R+'build/bin';os.makedirs(b,exist_ok=True)
    import imageio_ffmpeg
    for n,s in(('ffmpeg',imageio_ffmpeg.get_ffmpeg_exe()),):
        if not os.path.lexists(b+'/'+n):os.symlink(s,b+'/'+n)
    open(b+'/python3','w').write(f'#!/bin/sh\nexec "{sys.executable}" "$@"\n');os.chmod(b+'/python3',0o755);os.environ['PATH']=b+':'+os.environ['PATH']
sync();O=W+'out/'+ep+'/';os.makedirs(O,exist_ok=True);m=json.load(open(W+f'episodes/{ep}/episode.json'));N=round(m['duration']/m.get('tempo',1)*24)
fr=[]
KP=W+f'episodes/{ep}/keep.json';KP=json.load(open(KP)) if os.path.exists(KP) else None
for d in sorted(glob.glob(R+'out/'+kf+'/s*')):
    if not KP or os.path.basename(d) in KP['keep']:fr+=sorted(glob.glob(d+'/*.jpg'))
if KP:fr=fr[:KP['frames']]
print('frames',len(fr),'needed',N);assert look or len(fr)==N,'frame count differs'
shutil.rmtree(O+'src',ignore_errors=True);os.makedirs(O+'src')
for i,f in enumerate(fr):os.symlink(f,O+f'src/{i:05d}.jpg')
shutil.copy(W+f'episodes/{ep}/vo_raw.mp3',O+'vo_raw.mp3')
subprocess.run(['python3','engine/words.py',ep],cwd=W,check=True)
class H(http.server.SimpleHTTPRequestHandler):
    extensions_map={**http.server.SimpleHTTPRequestHandler.extensions_map,'.js':'text/javascript','.woff2':'font/woff2','.svg':'image/svg+xml'}
    def log_message(self,*a):pass
srv=http.server.ThreadingHTTPServer(('127.0.0.1',0),functools.partial(H,directory=W));threading.Thread(target=srv.serve_forever,daemon=True).start()
from playwright.sync_api import sync_playwright
done=[]
CH='/Applications/Google Chrome.app/Contents/MacOS/Google Chrome'
def work(k,n,out):
    with sync_playwright() as p:
        b=p.chromium.launch(executable_path=CH,headless=True);g=b.new_page();g.on('pageerror',lambda e:print('ERR',e));g.goto(f'http://127.0.0.1:{srv.server_port}/engine/index.html?ep={ep}');g.wait_for_function('window.ready',timeout=300000)
        js='async t=>[await jpg(t),JSON.parse(JSON.stringify(boxes))]'
        c3=json.load(open(W+'covers.json')).get(ep)
        if out in('look','bg') and isinstance(c3,dict):
            os.makedirs(W+'covers',exist_ok=True);open(W+f'covers/{ep}.jpg','wb').write(base64.b64decode(g.evaluate('([t,L,s])=>cover(t,L,s)',[c3['t'],c3['lines'],c3.get('small','')]).split(',')[1]))
        if out=='look':
            os.makedirs(O+'look',exist_ok=True)
            for t in look:open(O+f'look/{t:06.2f}.jpg','wb').write(base64.b64decode(g.evaluate(js,t)[0].split(',')[1]))
        elif out=='bg':
            g.evaluate('window.noText=1');Z=m.get('tempo',1);c=json.load(open(W+f'episodes/{ep}/chunks.json'));o=[];os.makedirs(O+'bg',exist_ok=True)
            for q in c:
                t=round((q[0][1]+q[-1][2])/2/Z,2);d,x=g.evaluate(js,t);f=f'{t:06.2f}.jpg';open(O+'bg/'+f,'wb').write(base64.b64decode(d.split(',')[1]));o.append([f,[y for y in x if y['k']=='caption']])
            json.dump(o,open(O+'bg.json','w'))
        else:
            for i in range(k,N,n):
                d,x=g.evaluate(js,(i+.01)/24);open(O+f'frames/{i:05d}.jpg','wb').write(base64.b64decode(d.split(',')[1]));out[i]=x
        done.append((k,out if isinstance(out,str) else 'frames'));b.close()  # closing can take minutes on a busy Mac: nobody waits for it
if look:work(0,1,'look');print('stills in',O+'look');sys.stdout.flush();os._exit(0)
shutil.rmtree(O+'frames',ignore_errors=True);os.makedirs(O+'frames');bx={};T=[threading.Thread(target=work,args=(k,4,bx),daemon=True) for k in range(4)];[(t.start(),time.sleep(3)) for t in T]
def wait(kind,n):
    t0=time.time()
    while sum(q[1]==kind for q in done)<n:
        time.sleep(.5);assert time.time()-t0<1500,'browser pages stopped working'
wait('frames',4)
json.dump({str(k):v for k,v in bx.items()},open(O+'boxes.json','w'));assert len(bx)==N;t=threading.Thread(target=work,args=(0,1,'bg'),daemon=True);t.start();wait('bg',1)
env={**os.environ,'CRF':'17','PRE':'medium'};a=subprocess.run([W+'engine/finish.sh',ep],env=env,capture_output=True,text=True);print(a.stdout[-1500:],a.stderr[-1500:]);c=subprocess.run(['python3',W+'engine/check.py',ep],env=env,capture_output=True,text=True);print(c.stdout,c.stderr[-1500:])
sys.stdout.flush();os._exit(0)
