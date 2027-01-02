"""Script gate, before any voiceover: python3 engine/script.py <episode>. Reads episodes/<episode>/script.json. Exit 1 if a rule in RULES.md 1c fails.
script.json: {"state": "...", "lines": ["...", ...], "story": {"question","answer_line","beats":[["but"|"therefore","..."]],"retell","send_to","feeling","shape","test"}}"""
import sys,json,re,os,glob
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__)));ep=sys.argv[1];d=json.load(open(f'{R}/episodes/{ep}/script.json'));L=d['lines'];S=d.get('story',{});bad=0
def g(n,ok,i=''):
    global bad;bad+=not ok;print(('PASS ' if ok else 'FAIL ')+n+(f'  [{i}]' if i else ''))
W=lambda t:re.findall(r'[^\s।,.?!…]+',t);n=[len(W(l)) for l in L]
NUM='सौ|हज़ार|लाख|करोड़|उन्नीस|अठारह|सत्रह|सोलह|पंद्रह|बीस|सदी|साल|किलोमीटर|मीटर|फ़ीट|जनवरी|फ़रवरी|मार्च|अप्रैल|मई|जून|जुलाई|अगस्त|सितंबर|अक्टूबर|नवंबर|दिसंबर|\\d'
hit=[w for w in W(L[1]) if re.fullmatch(NUM,w)]
g('1c.1 first line 12 words or fewer',n[0]<=12,f'{n[0]}');g('1c.1 state named in first line',any(x in L[0] for x in d['state'].split('|')))
g('1c.2 no date, count or distance in line two',not hit,' '.join(hit))
q=S.get('question','');a=S.get('answer_line',-1);g('1c.3 one question',bool(q))
at=sum(n[:a])/sum(n) if 0<=a<len(L) else 0;g('1c.3 answered at 75% or later',at>=.75,f'{at:.0%}')
b=S.get('beats',[]);g('1c.4 beats joined by but/therefore',len(b)>=4 and all(x[0] in('but','therefore') for x in b),f'{len(b)} beats')
r=W(S.get('retell',''));g('1c.6 retell in 16 words',0<len(r)<=16,f'{len(r)}');g('1c.7 who it is sent to',len(W(S.get('send_to','')))>=4)
g('1c.7 last feeling',S.get('feeling') in('awe','surprise','pride','laughter','anger'),S.get('feeling',''))
o=sorted((f for f in glob.glob(f'{R}/episodes/*/script.json') if f'/{ep}/' not in f),key=os.path.getmtime)[-2:];sh=[json.load(open(f))['story'].get('shape') for f in o]
g('1c.8 shape differs from last two',bool(S.get('shape')) and S['shape'] not in sh,S.get('shape',''));g('1c.9 one planned test',bool(S.get('test')))
t=sum(n);g('length 70-125 words',70<=t<=125,f'{t}');sys.exit(bool(bad))
