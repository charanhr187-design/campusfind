import os, tempfile
os.environ.update(DB_PATH=os.path.join(tempfile.mkdtemp(), "t.db"), REVIEW_KEY="test")
import app as a
from dsa import *

def test_structures():
    assert Stack().pop() is None and Queue().dequeue() is None
    h = HashTable(1)
    for i in range(50): h.put(i, i)
    assert h.get(49) == 49 and h.get(99) is None
    data = a.seed(100, a.random.Random(1))
    for f in (bubble_sort, insertion_sort):
        assert [r["name"].lower() for r in f(data, "name")[0]] == sorted(r["name"].lower() for r in data)
    assert linear_search(data, "nothing")[0] == []

def test_delete_undo_and_claims():
    c = a.app.test_client(); c.get("/")
    with c.session_transaction() as s: tok = s["token"]
    post = lambda url, **d: c.post(url, data=dict(d, token=tok), follow_redirects=True)
    assert c.post("/undo").status_code == 400
    assert post("/undo").status_code == 403
    post("/login", key="test")
    post("/delete/1"); assert a.by_id.get(1) is None
    post("/undo"); assert a.by_id.get(1)
    item = a.records.find(lambda r: r["type"] == "found")
    for name in ("Asha", "Ravi"): post(f"/claim/{item['id']}", claimant=name, proof="sticker")
    assert a.claims.peek()["claimant"] == "Asha"
    post("/review/approved"); assert item["status"] == "returned"
    post("/review/approved"); assert a.claims.peek()["claimant"] == "Ravi"
    post("/review/rejected"); assert a.claims.peek() is None
    assert c.get("/?perf=1&q=key&sort=date&match=1").status_code == 200
