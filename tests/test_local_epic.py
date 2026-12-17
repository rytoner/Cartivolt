import json
from carthage.sources.epic import load_v2

def test_local_epic(tmp_path):
    p = tmp_path / "cache/prod"
    lib = p / "account/demo/library-cache.json"
    lib.parent.mkdir(parents=True)
    rows = [dict(recordType="APPLICATION", owned=True, title=k,
                 appId=dict(itemId=k, namespaceId="ns", appName=k)) for k in ("Game","Extra","Other")]
    lib.write_text(json.dumps(dict(items=rows)))
    (p / "catalog-cache.json").write_text(json.dumps(dict(items={
        k:dict(item=dict(categories=[dict(path="addons" if k=="Extra" else "games")]))
        for k in ("Game","Extra","Other")})))
    line = json.dumps(dict(complete=True, dir=str(tmp_path), namespace="ns", itemId="Game",
                           artifactId="Game", launchExecutable="Game.exe"))
    (tmp_path / "installations.jsonl").write_text(line+"\n"+line+"\n{")
    assert [(g["name"],g["installed"]) for g in load_v2(tmp_path)] == [("Game",True),("Other",False)]
    second = p / "account/second/library-cache.json"
    second.parent.mkdir()
    second.write_text(lib.read_text())
    assert len(load_v2(tmp_path)) == 1
