import json
from roughcut import select, edl
clips = json.load(open("data/transcripts.json"))
events = select(clips, ["started", "customer", "hiring"])
for e in events:
    print(f"{e['clip']:18} {e['in']:5.2f}-{e['out']:5.2f}  [{', '.join(e['hits'])}]  {e['text']}")
print()
print(edl("ROUGH CUT - STORY", events))
