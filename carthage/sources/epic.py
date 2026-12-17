"""Epic Games Store games on Windows, from the launcher's own install manifests — no network.

- installed:  %ProgramData%\\Epic\\EpicGamesLauncher\\Data\\Manifests\\*.item, one JSON file per
              installed item (games, DLC, engines…); only complete game installs count
- launch:     the link Epic's own desktop shortcuts use,
              com.epicgames.launcher://apps/<namespace>%3A<item id>%3A<app name>?action=launch&silent=true
              which hands the launch to the Epic Games Launcher

The game then runs from its install folder, which is how launcher_win.py tracks it. Games
on Linux reach Carthage through Heroic instead (sources/heroic.py).
"""

import json
import os
from pathlib import Path


def manifests_dir():
    return Path(os.environ.get("PROGRAMDATA", r"C:\ProgramData")) / "Epic" / "EpicGamesLauncher" / "Data" / "Manifests"


def _is_game(m):
    """A finished install of a game itself: not DLC (its AppName differs from the main game's),
    not the Unreal Engine or other tools, not a half-downloaded one."""
    if m.get("bIsIncompleteInstall"):
        return False
    app, main = m.get("AppName", ""), m.get("MainGameAppName", "")
    if main and app != main:
        return False
    cats = [c.lower() for c in m.get("AppCategories") or []]
    if cats and "games" not in cats:
        return False
    return bool(app and m.get("InstallLocation"))


def launch_url(m):
    ids = "%3A".join((m.get("CatalogNamespace", ""), m.get("CatalogItemId", ""), m.get("AppName", "")))
    return f"com.epicgames.launcher://apps/{ids}?action=launch&silent=true"


def load_from(folder):
    """[{id, name, launch, install_dir, short_id}] from a Manifests folder (any platform, for tests)."""
    games = {}
    for f in sorted(Path(folder).glob("*.item")):
        try:
            m = json.loads(f.read_text(encoding="utf-8", errors="replace"))
        except (OSError, ValueError):
            continue
        if not isinstance(m, dict) or not _is_game(m):
            continue
        app = m["AppName"]
        if app in games or not Path(m["InstallLocation"]).is_dir():
            continue
        games[app] = {
            "id": f"epic_{app.lower()}",
            "name": m.get("DisplayName") or app,
            "launch": launch_url(m),
            "install_dir": m["InstallLocation"],
            "short_id": app[:6].upper(),
        }
    return list(games.values())


def load():
    if os.name != "nt":
        return []
    games = {g["id"]: g for g in load_from(manifests_dir())}
    if os.environ.get("LOCALAPPDATA"):
        for g in load_v2(local_root()):
            if g["installed"] or g["id"] not in games:
                games[g["id"]] = g
            elif g.get("art_urls"):
                games[g["id"]]["art_urls"] = g["art_urls"]
    return list(games.values())


def local_root():
    return Path(os.environ["LOCALAPPDATA"]) / "com.epicgames.eglv2"


def read_object(path):
    try:
        data = json.loads(path.read_bytes())
        return data if isinstance(data, dict) else {}
    except (OSError, ValueError):
        return {}


def libraries(root):
    return list((root / "cache/prod/account").glob("*/library-cache.json"))


def load_v2(root):
    from urllib.parse import quote
    games = {}
    def add(ns, item, app, name, folder=""):
        if not all(isinstance(s, str) and s for s in (ns, item, app, name)):
            return
        key = app.casefold()
        if key in games and not folder:
            games[key]["name"] = name
            return
        uri = "com.epicgames.launcher://apps/" + "%3A".join(quote(s, safe="") for s in (ns, item, app))
        games[key] = dict(id="epic_"+key, name=name, short_id=app[:6].upper(),
                          launch=uri+"?action=launch&silent=true", install_dir=folder, installed=bool(folder))
    try:
        lines = (root / "installations.jsonl").read_bytes().splitlines()
    except OSError:
        lines = []
    for line in lines:
        try:
            row = json.loads(line)
            if not isinstance(row, dict) or not row.get("complete") or not row.get("launchExecutable"):
                continue
            folder = Path(row["dir"])
            if folder.is_absolute() and folder.is_dir():
                add(row["namespace"], row["itemId"], row["artifactId"], folder.name, str(folder))
        except (KeyError, ValueError, TypeError, OSError):
            continue
    files = libraries(root)
    if len(files) == 1:
        catalog = read_object(root / "cache/prod/catalog-cache.json").get("items") or {}
        for row in read_object(files[0]).get("items") or []:
            if not isinstance(row, dict) or not row.get("owned") or row.get("recordType") != "APPLICATION":
                continue
            a = row.get("appId") or {}
            item = a.get("itemId")
            entry = catalog.get(item, {}).get("item") or {}
            cats = {x.get("path") for x in entry.get("categories") or []}
            if "games" in cats and ("addons" not in cats or "addons/launchable" in cats) and not cats.intersection({"digitalextras", "engines"}):
                add(a.get("namespaceId"), item, a.get("appName"), row.get("title") or entry.get("title"))
                game = games.get((a.get("appName") or "").casefold())
                if game:
                    images = {i.get("type"): i.get("url") for i in entry.get("keyImages") or [] if isinstance(i, dict)}
                    game["art_urls"] = tuple(images[t] for t in ("DieselGameBoxTall", "DieselGameBox")
                                             if isinstance(images.get(t), str) and images[t].startswith(
                                                 ("https://cdn1.epicgames.com/", "https://cdn2.epicgames.com/")))
    return list(games.values())
