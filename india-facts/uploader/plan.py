"""Give every video that is not uploaded yet the next free slot: 3 a day, India time."""
import json, os, sys
from datetime import datetime, timedelta, timezone
IST = timezone(timedelta(hours=5, minutes=30))
now = datetime.fromisoformat(os.environ["ZN_NOW"]) if os.environ.get("ZN_NOW") else datetime.now(IST)
first = now + timedelta(minutes=30)          # time to sign in and upload
first += timedelta(minutes=-first.minute % 5, seconds=-first.second, microseconds=-first.microsecond)
at = lambda d, h, m: (now + timedelta(days=d)).replace(hour=h, minute=m, second=0, microsecond=0)
used = set()
for f in os.listdir("done"):
    ep = f[:-5]
    if f.endswith(".json") and os.path.exists(f"meta/{ep}.json"):
        used.add(datetime.fromisoformat(json.load(open(f"meta/{ep}.json"))["publishAt"]))
day0 = [t for t in (at(0, 13, 0), at(0, 16, 0), at(0, 19, 30), at(0, 21, 30)) if t >= first]
today_used = sum(t.date() == now.date() for t in used)
if len(day0) < 3 and not today_used and now.hour < 21:
    day0 = [first] + [t for t in day0 if t - first >= timedelta(minutes=60)]
slots = [t for t in day0 if t not in used][:max(0, 3 - today_used)]
for d in range(1, 30):
    slots += [t for t in (at(d, 13, 0), at(d, 16, 0), at(d, 19, 30)) if t not in used]
todo = [v for v in json.load(open("videos.json")) if not os.path.exists(f"done/{v['episode']}.json")]
with open("meta/plan.tsv", "w") as out:
    for v, t in zip(todo, slots):
        ep = v["episode"]
        json.dump(dict(title=v["title"], description=v["description"], tags=v["tags"], privacyStatus="private",
                       publishAt=t.isoformat(), madeForKids=False, embeddable=True, publicStatsViewable=True,
                       categoryId="27", language="hi"), open(f"meta/{ep}.json", "w"), ensure_ascii=False, indent=1)
        when = t.strftime("%a %d %b, %I:%M %p IST")
        out.write(f"{v['order']}\t{ep}\t{when}\t{v.get('url') or '-'}\n")
        print(f"{when:28} {v['title']}")
