"""Short before/after of the finishing layer on frames that exist: ../.venv/bin/python preview3d.py <episode> <kf folder> <from> <to> [branch files to refresh ...]
Writes out/prev-old.mp4, out/prev-new.mp4 and out/prev-both.mp4 (side by side, with the voice)."""
import sys,os,glob,json,subprocess,shutil,threading,functools,http.server,base64
R=os.path.dirname(os.path.abspath(__file__))+'/';W=R+'build/india-facts/';ep,kf,a,b=sys.argv[1],sys.argv[2],float(sys.argv[3]),float(sys.argv[4])
os.environ['PATH']=R+'build/bin:'+os.environ['PATH']
for f in sys.argv[5:]:
    os.makedirs(os.path.dirname(W+f),exist_ok=True);d=subprocess.run(['gh','api',f'repos/vikasbanjare/opencap/contents/india-facts/{f}?ref=claude/bold-brahmagupta-nkt070','-H','Accept: application/vnd.github.raw'],capture_output=True,check=True).stdout;open(W+f,'wb').write(d)
O=W+f'out/{ep}/';shutil.rmtree(O+'src',ignore_errors=True);os.makedirs(O+'src');fr=[]
for d in sorted(glob.glob(R+f'out/{kf}/s*')):
    q=sorted(x for x in glob.glob(d+'/*.jpg') if os.path.getsize(x)>1000)
    fr+=q
for i,f in enumerate(fr):os.symlink(f,O+f'src/{i:05d}.jpg')
print('frames ready',len(fr),'=',round(len(fr)/24,1),'s');b=min(b,len(fr)/24-.2)
shutil.copy(W+f'episodes/{ep}/vo_raw.mp3',O+'vo_raw.mp3');subprocess.run(['python3','engine/words.py',ep],cwd=W,check=True)
class H(http.server.SimpleHTTPRequestHandler):
    extensions_map={**http.server.SimpleHTTPRequestHandler.extensions_map,'.js':'text/javascript','.woff2':'font/woff2','.svg':'image/svg+xml'}
    def log_message(self,*x):pass
srv=http.server.ThreadingHTTPServer(('127.0.0.1',0),functools.partial(H,directory=W));threading.Thread(target=srv.serve_forever,daemon=True).start()
from playwright.sync_api import sync_playwright
I=list(range(int(a*24),int(b*24)))
def work(tag,k,n):
    with sync_playwright() as p:
        w=p.chromium.launch(executable_path='/Applications/Google Chrome.app/Contents/MacOS/Google Chrome',headless=True);g=w.new_page();g.on('pageerror',lambda e:print('ERR',e));g.goto(f'http://127.0.0.1:{srv.server_port}/engine/index.html?ep={ep}'+('&nofx=1' if tag=='old' else ''));g.wait_for_function('window.ready',timeout=60000)
        if tag=='new' and k==0:print('beats',[[round(x,2) for x in q['h']] for q in g.evaluate('window.beats')][:16])
        for i in I[k::n]:open(R+f'out/prev-{tag}/{i:05d}.jpg','wb').write(base64.b64decode(g.evaluate('t=>jpg(t)',(i+.01)/24).split(',')[1]))
        w.close()
T=[]
for tag in('old','new'):
    shutil.rmtree(R+f'out/prev-{tag}',ignore_errors=True);os.makedirs(R+f'out/prev-{tag}')
    for k in range(3):T.append(threading.Thread(target=work,args=(tag,k,3)))
[t.start() for t in T];[t.join() for t in T]
for tag in('old','new'):subprocess.run(['ffmpeg','-v','error','-y','-framerate','24','-start_number',str(I[0]),'-i',R+f'out/prev-{tag}/%05d.jpg','-ss',str(a),'-i',O+'vo.mp3','-t',str(b-a),'-c:v','libx264','-crf','19','-pix_fmt','yuv420p','-c:a','aac',R+f'out/prev-{tag}.mp4'],check=True)
subprocess.run(['ffmpeg','-v','error','-y','-i',R+'out/prev-old.mp4','-i',R+'out/prev-new.mp4','-filter_complex','[0:v]scale=540:-2[x];[1:v]scale=540:-2[y];[x][y]hstack[v]','-map','[v]','-map','1:a','-c:v','libx264','-crf','20','-pix_fmt','yuv420p','-c:a','aac',R+'out/prev-both.mp4'],check=True);print('done')
