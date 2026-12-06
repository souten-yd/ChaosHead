import json
from pathlib import Path
root=Path(__file__).resolve().parents[1]
def read(p): return json.loads((root/p).read_text())
chars=read("story/characters.json")
campaign=read("story/campaign.json")
stages=read("runtime/stages.json")["stages"]
factions={x["key"]:x["id"] for x in read("runtime/factions.json")}
ids={x["id"] for x in chars}
assert len(ids)==len(chars)==65
assert [x["stage"] for x in campaign]==list(range(1,101))
for x,s in zip(campaign,stages):
    assert x["enemyFaction"]==factions[s["bgmFaction"]]
    assert x["enemyKeys"]==s["enemyKeys"]
    for scene in x["scenes"].values():
        for line in scene:
            assert line["speaker"] in ids and line["text"].strip()
print("65 characters and 100 stage references validated")
