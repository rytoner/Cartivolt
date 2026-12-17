from carthage import store, shops
from carthage.settings import Settings

def test_install_default():
    assert Settings.DEFAULTS["installedFirst"] is True

def test_epic_filtered_page_retains_more():
    def fetch(url):
        return {"data":{"Catalog":{"searchStore":{"elements":[{"offerType":"DLC"}]*30}}}}
    state={}
    assert shops.epic_search(fetch,"","ES",None,30,30,paging=state)==[]
    assert state["more"]

def test_steam_next_page(monkeypatch):
    def fetch(url, q):
        assert q["start"]==60
        return {"items":[{"logo":"https://example.com/subs/123/test.jpg","name":"Pack"}]}
    monkeypatch.setattr(store,"country",lambda:"ES")
    monkeypatch.setattr(store,"_fetch_json",fetch)
    class Shop:
        SORTS={}
        def _hide_adult(self): return False
    state={}
    rows=store.Store._steam_query(Shop(),page=2,paging=state)
    assert rows[0]["external"]=="https://store.steampowered.com/sub/123/"
    assert not state["more"]
