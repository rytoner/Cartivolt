"""Cartivolt 2 local profile isolation. Never write into a previous edition."""
import os, re, shutil
from pathlib import Path

ROOT = Path(os.environ.get("LOCALAPPDATA") or Path.home()) / "Cartivolt2"
def valid(name):
    return bool(re.fullmatch(r"[a-z0-9][a-z0-9_-]{0,23}", name)) and not re.fullmatch(r"con|aux|nul|prn|com[0-9]|lpt[0-9]", name)
try:
    ACTIVE = (ROOT / "active.txt").read_text().strip()
except OSError:
    ACTIVE = "principal"
if not valid(ACTIVE):
    ACTIVE = "principal"
HOME = ROOT / "profiles" / ACTIVE
CONFIG = HOME / "config"
CACHE = HOME / "cache"

def prepare():
    HOME.mkdir(parents=True, exist_ok=True)
    if ACTIVE != "principal" or (HOME / ".initialized").exists():
        return
    old = Path(os.environ.get("XDG_CONFIG_HOME") or Path.home()/".config")/"carthage"
    cache = Path(os.environ.get("XDG_CACHE_HOME") or Path.home()/".cache")/"carthage"
    for src,dst,names in [(old,CONFIG,["settings.json","games.json","playtime.json","headers"]),
                          (cache,CACHE,["art","genres.json","steam_owned.json","steam_family.json"])]:
        dst.mkdir(parents=True,exist_ok=True)
        for name in names:
            source,target=src/name,dst/name
            if target.exists() or source.is_symlink():
                continue
            try:
                if source.is_file():
                    shutil.copyfile(source,target)
                elif source.is_dir():
                    target.mkdir()
                    for child in source.iterdir():
                        if child.is_file() and not child.is_symlink() and child.suffix.lower() in {".jpg",".png",".json",".webp"}:
                            shutil.copyfile(child,target/child.name)
            except OSError:
                continue
    (HOME / ".initialized").touch()

def select(name):
    name=name.strip().lower()
    if not valid(name):
        return "Usa de 1 a 24 letras sin acentos, números, guion o guion bajo."
    try:
        (ROOT/"profiles"/name).mkdir(parents=True,exist_ok=True)
        tmp=ROOT/"active.tmp"
        tmp.write_text(name)
        tmp.replace(ROOT/"active.txt")
        return "Al reiniciar se abrirá el perfil " + name
    except OSError:
        return "No se pudo guardar el perfil."
