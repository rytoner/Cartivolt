from carthage import profiles, fusion, updater
from carthage.sources import ubisoft
from types import SimpleNamespace as NS
from PySide6.QtGui import QWindow

def test_local_profile(tmp_path,monkeypatch):
    monkeypatch.setattr(profiles,"ROOT",tmp_path)
    for n in ("..","../old","C:/tmp","con","aux",""):
        assert not profiles.valid(n)
    profiles.select("Prueba")
    assert (tmp_path/"active.txt").read_text()=="prueba"
    assert (tmp_path/"profiles/prueba").is_dir()

def test_ubisoft(tmp_path):
    assert ubisoft.game("135",tmp_path)["launch"]=="uplay://launch/135/0"
    assert not ubisoft.game("123",tmp_path/"absent")
    assert not ubisoft.game("oops",tmp_path)

def test_update():
    data={"name":"Cartivolt2.exe","digest":"sha256:"+"a"*64,"browser_download_url":"https://github.com/rytoner/Cartivolt/releases/download/v2.1/Cartivolt2.exe"}
    assert updater.portable_asset({"assets":[data]})==data
    for field in data:
        assert not updater.portable_asset({"assets":[dict(data,**{field:"bad"})]})
    assert updater._parse("v0.4.1-eclipse.1") < updater._parse("2.0.0")

def test_accounts(monkeypatch):
    monkeypatch.setattr(fusion.steam,"find_root",lambda:profiles.ROOT)
    monkeypatch.setattr(fusion.vdf,"load",lambda _:dict(users={str(i):dict(accountname="user"+str(i),personaname="User") for i in [1234,5678]}))
    a,b=fusion.steam_accounts()
    assert a["name"]!=b["name"]

def test_focus():
    calls=[]
    window=NS(visibility=lambda: QWindow.Maximized,showMinimized=lambda:calls.append("min"),setVisibility=calls.append)
    settings=NS(focusGame=True,minClient=False)
    state=NS(playing=set(),armed={"test":"steam"},window=window,restore=None,b=NS(_settings=settings,_sessions=NS(_rows=[])))
    state.collect=lambda: fusion.Fusion.collect(state)
    fusion.Fusion.state(state,"test","running")
    window.visibility=lambda:QWindow.Minimized
    fusion.Fusion.state(state,"test","ended")
    assert calls==["min",QWindow.Maximized]
