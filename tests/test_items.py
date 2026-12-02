def make_payload(**kw):
    base = {"title": "Found keys", "description": "near metro",
            "item_type": "found", "category": "keys", "contact": "tg:@me"}
    base.update(kw); return base

def test_create_item(client):
    r = client.post("/items", json=make_payload())
    assert r.status_code == 201
    assert r.json()["resolved"] is False

def test_create_invalid_short_title(client):
    r = client.post("/items", json=make_payload(title="ab"))
    assert r.status_code == 422

def test_list_and_filter(client):
    client.post("/items", json=make_payload(item_type="found"))
    client.post("/items", json=make_payload(item_type="lost", category="phone"))
    found = client.get("/items", params={"item_type": "found"}).json()
    assert len(found) == 1 and found[0]["item_type"] == "found"

def test_search_by_keyword(client):
    client.post("/items", json=make_payload(title="Black umbrella"))
    client.post("/items", json=make_payload(title="Red wallet", category="wallet"))
    r = client.get("/items", params={"q": "umbrella"}).json()
    assert len(r) == 1 and "umbrella" in r[0]["title"].lower()

def test_resolve(client):
    item = client.post("/items", json=make_payload()).json()
    r = client.patch(f"/items/{item['id']}/resolve")
    assert r.status_code == 200 and r.json()["resolved"] is True

def test_update_and_delete(client):
    item = client.post("/items", json=make_payload()).json()
    r = client.patch(f"/items/{item['id']}", json={"title": "New title"})
    assert r.json()["title"] == "New title"
    assert client.delete(f"/items/{item['id']}").status_code == 204
    assert client.get(f"/items/{item['id']}").status_code == 404

def test_stats(client):
    client.post("/items", json=make_payload(item_type="lost"))
    client.post("/items", json=make_payload(item_type="found"))
    s = client.get("/stats").json()
    assert s["total"] == 2 and s["lost"] == 1 and s["found"] == 1