"""Vortex-inspired client controls and local profiles for Cartivolt 2."""
import ctypes, os, re, subprocess, threading, time
from ctypes import wintypes as w
import psutil
from PySide6.QtCore import QObject, Property, Signal, Slot, QTimer
from PySide6.QtGui import QWindow
from . import profiles, vdf
from .sources import steam

CLIENTS = {
    "steam": ("Steam", {"steam.exe"}),
    "epic": ("Epic Games", {"epicgameslauncher.exe"}),
    "ea": ("EA app", {"eadesktop.exe"}),
    "ubisoft": ("Ubisoft Connect", {"upc.exe","ubisoftconnect.exe","ubisoftgamelauncher.exe"}),
    "riot": ("Riot Client", {"riotclientux.exe","riotclientservices.exe"}),
    "battlenet": ("Battle.net", {"battle.net.exe"}),
}

def steam_accounts():
    root=steam.find_root()
    if not root:
        return []
    try:
        users=vdf.load(root/"config"/"loginusers.vdf").get("users",{})
        return [dict(login=a["accountname"],name=(a.get("personaname") or a["accountname"]) + " · " + str(sid)[-4:],
                     active=a.get("mostrecent")=="1") for sid,a in users.items()
                if isinstance(a,dict) and re.fullmatch(r"[a-zA-Z0-9_]{1,64}",a.get("accountname",""))]
    except (OSError,ValueError,TypeError):
        return []

def minimize_client(source):
    if os.name!="nt" or source not in CLIENTS:
        return
    user=ctypes.WinDLL("user32")
    callback=ctypes.WINFUNCTYPE(w.BOOL,w.HWND,w.LPARAM)
    user.GetWindowTextW.argtypes=[w.HWND,w.LPWSTR,ctypes.c_int]
    user.GetWindowThreadProcessId.argtypes=[w.HWND,ctypes.POINTER(w.DWORD)]
    user.ShowWindowAsync.argtypes=[w.HWND,ctypes.c_int]
    user.IsWindowVisible.argtypes=[w.HWND]
    user.IsIconic.argtypes=[w.HWND]
    @callback
    def visit(hwnd,_):
        if not user.IsWindowVisible(hwnd) or user.IsIconic(hwnd):
            return True
        pid=w.DWORD()
        user.GetWindowThreadProcessId(hwnd,ctypes.byref(pid))
        try:
            if psutil.Process(pid.value).name().lower() not in CLIENTS[source][1]:
                return True
        except psutil.Error:
            return True
        text=ctypes.create_unicode_buffer(512)
        user.GetWindowTextW(hwnd,text,len(text))
        if text.value and not re.search("login|sign in|iniciar sesi|verifi|actualiza|update|guard|contrase",text.value,re.I):
            user.ShowWindowAsync(hwnd,7)
        return True
    user.EnumWindows(visit,0)

class Fusion(QObject):
    notice=Signal(str)
    def __init__(self,backend,fake):
        super().__init__(backend)
        self.b=backend
        self.fake=fake or bool(os.environ.get("GC_DEMO"))
        self.armed={}
        self.playing=set()
        self.restore=None
        self.busy=False
        self.proc=psutil.Process()
        self.proc.cpu_percent()
        backend._sessions.stateChanged.connect(self.state)
        backend._sessions.countChanged.connect(self.collect)

    def arm(self,g):
        if not self.fake and g.source!="carthage":
            self.armed[g.game_id]=g.source

    def state(self,gid,state):
        if state=="running" and gid in self.armed:
            source=self.armed.pop(gid)
            self.playing.add(gid)
            if self.b._settings.minClient:
                QTimer.singleShot(800,lambda: minimize_client(source) if gid in self.playing else None)
            win=getattr(self,"window",None)
            if win and self.b._settings.focusGame and win.visibility() != QWindow.Minimized:
                self.restore=win.visibility()
                win.showMinimized()
        elif state in ("ended","failed","crashed"):
            self.armed.pop(gid,None)
            self.playing.discard(gid)
            self.collect()

    def collect(self):
        active={s.game.game_id for s in self.b._sessions._rows if s.state!="ended"}
        self.playing.intersection_update(active)
        self.armed={k:v for k,v in self.armed.items() if k in active}
        if not self.playing and self.restore is not None:
            if self.window.visibility() == QWindow.Minimized:
                self.window.setVisibility(self.restore)
            self.restore=None

    @Slot(result="QVariantMap")
    def stats(self):
        names={(p.info["name"] or "").lower() for p in psutil.process_iter(["name"])}
        games=self.b._library._games
        rows=[dict(name=label,online=bool(names & exes),total=sum(g.source==key for g in games),
                   local=sum(g.source==key and g.installed for g in games)) for key,(label,exes) in CLIENTS.items()]
        rss=self.proc.memory_info().rss
        sessions=[]
        for s in self.b._sessions._rows:
            if s.state!="running": continue
            used=0
            for pid in s.pids:
                try: used+=psutil.Process(pid).memory_info().rss
                except psutil.Error: pass
            sessions.append(f"{s.game.title} · {int(time.time()-s.started)//60} min · {used//1048576} MiB")
        return dict(clients=rows,ram=rss//1048576,cpu=round(self.proc.cpu_percent()/(psutil.cpu_count() or 1),1),
                    system=psutil.virtual_memory().percent,sessions="  /  ".join(sessions),
                    total=len(games),local=sum(bool(g.installed) for g in games))

    @Slot(result="QVariantList")
    def accounts(self):
        return steam_accounts()

    @Slot(str)
    def switchAccount(self,name):
        if self.fake or self.busy or name not in [a["login"] for a in steam_accounts()]:
            return
        if any(s.state!="ended" for s in self.b._sessions._rows):
            self.notice.emit("Cierra las partidas antes de cambiar de cuenta.")
            return
        root=steam.find_root()
        if not root or not (root/"steam.exe").is_file(): return
        self.busy=True
        def switch():
            try:
                def running():
                    return any((p.info["name"] or "").lower()=="steam.exe" for p in psutil.process_iter(["name"]))
                def run(*args):
                    subprocess.Popen([str(root/"steam.exe"),*args],cwd=root)
                if running():
                    self.notice.emit("Esperando a que Steam termine de cerrar…")
                    run("-shutdown")
                    for _ in range(60):
                        time.sleep(.5)
                        if not running(): break
                    else:
                        self.notice.emit("Steam sigue abierto. No se ha forzado el cierre.")
                        return
                run("-login",name)
                self.notice.emit("Completa el acceso en Steam y pulsa Actualizar biblioteca.")
            except OSError:
                self.notice.emit("No se pudo iniciar Steam.")
            finally:
                self.busy=False
        threading.Thread(target=switch,daemon=True).start()

    @Property(str,constant=True)
    def profile(self): return profiles.ACTIVE

    @Slot(result="QStringList")
    def profilesList(self):
        return sorted(x.name for x in (profiles.ROOT/"profiles").glob("*") if x.is_dir() and profiles.valid(x.name))

    @Slot(str,result=str)
    def setProfile(self,name): return profiles.select(name)
