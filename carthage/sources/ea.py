"""Windows EA app games with a registered executable in their installation directory."""
import hashlib
from pathlib import Path


def load():
    import winreg as reg
    games = {}
    for view in (reg.KEY_WOW64_32KEY, reg.KEY_WOW64_64KEY):
        try:
            root = reg.OpenKey(reg.HKEY_LOCAL_MACHINE, r"SOFTWARE\Microsoft\Windows\CurrentVersion\Uninstall",
                               0, reg.KEY_READ | view)
        except OSError:
            continue
        with root:
            for n in range(reg.QueryInfoKey(root)[0]):
                try:
                    with reg.OpenKey(root, reg.EnumKey(root, n)) as k:
                        def value(field):
                            return reg.QueryValueEx(k, field)[0].strip()
                        if "eaInstaller\\".lower() not in value("UninstallString").lower():
                            continue
                        name = value("DisplayName")
                        folder = Path(value("InstallLocation").strip('"'))
                        exe = Path(value("DisplayIcon").split('",')[0].removesuffix(",0").strip('"'))
                        if (not folder.is_absolute() or not exe.is_absolute() or not exe.is_relative_to(folder)
                                or exe.suffix.lower() != ".exe" or not exe.is_file() or name.lower() == "ea app"):
                            continue
                        uid = hashlib.sha256(name.casefold().encode()).hexdigest()[:16]
                        games[uid] = dict(id="ea_"+uid, name=name, launch=f'"{exe}"',
                                          install_dir=str(folder), short_id=uid[:6].upper())
                except (OSError, ValueError, AttributeError):
                    continue
    return list(games.values())
