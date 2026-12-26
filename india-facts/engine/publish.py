"""publish.json -> PUBLISH.md"""
import json,os
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__)));H=open(R+'/PUBLISH.md').read().split('## Video 1:')[0]
b=lambda s:'\n\n```\n'+s+'\n```\n\n'
open(R+'/PUBLISH.md','w').write(H+''.join(f"## Video {x['order']}: {x['episode']}\n\n"+(f"**Style in the test:** {x['style']}\n\n" if 'style' in x else '')+f"**Title:** {x['title']}\n\n**Description:**"+b(x['description'])+f"**Tags:** {', '.join(x['tags'])}\n\n**Instagram caption:**"+b(x['instagram'])+f"**Cover:** `{x['cover']}`\n\n" for x in json.load(open(R+'/publish.json'))))
