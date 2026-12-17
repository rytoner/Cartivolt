"""Ubisoft Connect local registry, adapted from Vortex."""
from pathlib import Path

def game(uid, directory):
    path=Path(directory)
    if not uid.isdecimal() or not path.is_absolute() or not path.is_dir() or not path.name:
        return None
    return dict(id="ubisoft_"+uid, name=path.name, short_id=uid, install_dir=str(path),
                launch=f"uplay://launch/{uid}/0")

def load():
    import winreg as r
    found={}
    for view in (r.KEY_WOW64_32KEY,r.KEY_WOW64_64KEY):
        try:
            with r.OpenKey(r.HKEY_LOCAL_MACHINE,r"SOFTWARE\Ubisoft\Launcher\Installs",0,r.KEY_READ|view) as key:
                for i in range(r.QueryInfoKey(key)[0]):
                    try:
                        uid=r.EnumKey(key,i)
                        with r.OpenKey(key,uid) as sub:
                            g=game(uid,r.QueryValueEx(sub,"InstallDir")[0])
                            if g:
                                found[uid]=g
                    except (OSError,ValueError,TypeError):
                        continue
        except OSError:
            continue
    return list(found.values())
