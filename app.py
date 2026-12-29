import os, random, secrets, sqlite3, time
from datetime import date, timedelta
from flask import Flask, abort, flash, redirect, render_template, request, session, url_for
from dsa import *

app = Flask(__name__)
app.secret_key = os.environ.get("SECRET_KEY") or secrets.token_hex(16)
REVIEW_KEY = os.environ.get("REVIEW_KEY")      # no key set = reviewer login disabled
DB = os.environ.get("DB_PATH", "campusfind.db")
FIELDS = ["name", "category", "description", "location", "date", "type", "status"]
CATS = ["ID card", "Book", "Keys", "Bottle", "Electronics"]
NAMES = [["Student ID card", "Library card"], ["DSA textbook", "Maths notebook"],
         ["Hostel keys", "Bike key"], ["Steel water bottle", "Blue sipper"],
         ["Wireless earbuds", "Scientific calculator", "USB drive"]]
PLACES = ["Library", "Canteen", "Lab 2", "Hostel block", "Auditorium", "Parking"]

def seed(n, rng):
    out = []
    for i in range(1, n + 1):
        c = rng.randrange(len(CATS))
        out.append(dict(id=i, name=rng.choice(NAMES[c]), category=CATS[c],
            description=f"Synthetic record {i}", location=rng.choice(PLACES),
            date=str(date(2026, 12, 1) + timedelta(rng.randrange(28))),
            type=rng.choice(["lost", "found"]), status="open"))
    return out

def db(sql, args=()):
    con = sqlite3.connect(DB)
    with con:
        cur = con.execute(sql, args)
        rows, last = cur.fetchall(), cur.lastrowid
    con.close()
    return rows, last

def index(r):
    by_id.put(r["id"], r)
    for table, key in ((by_name, r["name"]), (by_cat, r["category"])):
        if table is by_cat and r["type"] != "found": continue
        k = " ".join(key.lower().split())
        ids = table.get(k) or LinkedList()
        ids.append(r["id"]); table.put(k, ids)

def unindex(r):
    by_id.remove(r["id"])
    for table, key in ((by_name, r["name"]), (by_cat, r["category"])):
        ids = table.get(" ".join(key.lower().split()))
        if ids: ids.remove(lambda i: i == r["id"])

def load():
    global records, by_id, by_name, by_cat, deleted, claims
    db("CREATE TABLE IF NOT EXISTS items(id INTEGER PRIMARY KEY AUTOINCREMENT," + ",".join(FIELDS) + ",deleted INTEGER DEFAULT 0)")
    db("CREATE TABLE IF NOT EXISTS claims(id INTEGER PRIMARY KEY AUTOINCREMENT,item_id,claimant,proof,status)")
    if not db("SELECT 1 FROM items LIMIT 1")[0]:
        for r in seed(60, random.Random(7)):
            save(r, new=True)
    records, by_id, by_name, by_cat = LinkedList(), HashTable(), HashTable(), HashTable()
    deleted, claims = Stack(), Queue()
    gone = []
    for row in db("SELECT id," + ",".join(FIELDS) + ",deleted FROM items ORDER BY id")[0]:
        r = dict(zip(["id"] + FIELDS, row))
        if row[-1]: gone.append((row[-1], r))
        else: records.append(r); index(r)
    for _, r in sorted(gone, key=lambda g: g[0]):   # restore order only, not assessed DSA
        deleted.push(r)
    for row in db("SELECT id,item_id,claimant,proof FROM claims WHERE status='pending' ORDER BY id")[0]:
        claims.enqueue(dict(zip(["id", "item_id", "claimant", "proof"], row)))

def save(r, new=False):
    values = [r[f] for f in FIELDS]
    if new:
        r["id"] = db(f"INSERT INTO items({','.join(FIELDS)}) VALUES({','.join('?'*7)})", values)[1]
    else:
        db(f"UPDATE items SET {','.join(f + '=?' for f in FIELDS)} WHERE id=?", values + [r["id"]])

def matches(lost):
    out = []
    ids = by_cat.get(lost["category"].lower()) or []
    for i in ids:
        f = by_id.get(i)
        if f["status"] != "open": continue
        score, why = 0, []
        if set(f["name"].lower().split()) & set(lost["name"].lower().split()):
            score += 3; why.append("similar name")
        if f["location"].lower() == lost["location"].lower():
            score += 2; why.append("same location")
        if abs((date.fromisoformat(f["date"]) - date.fromisoformat(lost["date"])).days) <= 3:
            score += 1; why.append("within 3 days")
        if score:
            out.append(dict(f, score=score, why=", ".join(["same category"] + why)))
    out, _ = insertion_sort([dict(m, rank=f"{9 - m['score']}") for m in out], "rank")
    return out[:5]

def performance():
    rows = []
    for n in (50, 100, 500):
        data = seed(n, random.Random(n))
        table = HashTable()
        for r in data: table.put(r["id"], r)
        def lookup():
            table.get(n); return None, table.comparisons
        for label, big_o, fn in (
                ("Linear search (miss)", "O(n)", lambda: linear_search(data, "zzz")),
                ("Hash lookup by ID", "O(1) average", lookup),
                ("Bubble sort by name", "O(n²)", lambda: bubble_sort(data, "name")),
                ("Insertion sort by name", "O(n²)", lambda: insertion_sort(data, "name"))):
            start = time.perf_counter()
            for _ in range(5): comps = fn()[1]
            rows.append((label, n, comps, (time.perf_counter() - start) * 200, big_o))
    return rows

@app.before_request
def csrf():
    session.setdefault("token", secrets.token_hex(16))
    if request.method == "POST" and request.form.get("token") != session["token"]:
        abort(400)

def reviewer():
    if not session.get("reviewer"): abort(403)

def read_form():
    r = {f: request.form.get(f, "").strip()[:200] for f in FIELDS[:6]}
    try: date.fromisoformat(r["date"])
    except ValueError: return None
    ok = r["name"] and r["location"] and r["category"] in CATS and r["type"] in ("lost", "found")
    return r if ok else None

@app.get("/")
def home():
    q, sort, algo = request.args.get("q", ""), request.args.get("sort", ""), request.args.get("algo", "bubble")
    shown, note = list(records), ""
    if q:
        if request.args.get("mode") == "exact":
            key = " ".join(q.lower().split())
            if q.isdigit():
                hit = by_id.get(int(q)); shown = [hit] if hit else []
                note = f"Hash lookup: {by_id.comparisons} comparisons"
            else:
                ids = by_name.get(key) or []
                note = f"Hash lookup: {by_name.comparisons} comparisons"
                shown = [by_id.get(i) for i in ids]
        else:
            shown, n = linear_search(records, q)
            note = f"Linear search: {n} records checked"
    if sort in ("name", "date"):
        fn = insertion_sort if algo == "insertion" else bubble_sort
        shown, c = fn(shown, sort)
        note += f" · {fn.__name__.replace('_', ' ')}: {c} comparisons"
    lost = by_id.get(request.args.get("match", type=int))
    edit = by_id.get(request.args.get("edit", type=int)) if session.get("reviewer") else None
    return render_template("index.html", items=shown, note=note, cats=CATS, edit=edit,
        lost=lost, found=matches(lost) if lost else [], claims=list(claims), undo=deleted.size,
        perf=performance() if request.args.get("perf") else None)

@app.post("/save")
def save_item():
    old = by_id.get(request.form.get("id", type=int))
    if old: reviewer()
    r = read_form()
    if not r:
        flash("Fill in name, category, location, date and type."); return redirect("/")
    if old:
        unindex(old); old.update(r); save(old); index(old); r = old
    else:
        r["status"] = "open"; save(r, new=True); records.append(r); index(r)
    flash(f"Saved item #{r['id']}.")
    return redirect(url_for("home", match=r["id"] if r["type"] == "lost" else None))

@app.post("/delete/<int:i>")
def delete(i):
    reviewer()
    r = records.remove(lambda x: x["id"] == i)
    if r:
        unindex(r); deleted.push(r)
        db("UPDATE items SET deleted=(SELECT MAX(deleted)+1 FROM items) WHERE id=?", (i,))
        flash(f"Deleted #{i}.")
    return redirect("/")

@app.post("/undo")
def undo():
    reviewer()
    r = deleted.pop()
    if r:
        records.append(r); index(r); db("UPDATE items SET deleted=0 WHERE id=?", (r["id"],))
    flash(f"Restored #{r['id']}." if r else "Nothing to undo.")
    return redirect("/")

@app.post("/claim/<int:i>")
def claim(i):
    r = by_id.get(i)
    name, proof = request.form.get("claimant", "").strip()[:80], request.form.get("proof", "").strip()[:200]
    if not (r and r["type"] == "found" and r["status"] == "open" and name and proof):
        flash("Claim needs an open found item, your name and proof.")
    else:
        cid = db("INSERT INTO claims(item_id,claimant,proof,status) VALUES(?,?,?,'pending')", (i, name, proof))[1]
        claims.enqueue(dict(id=cid, item_id=i, claimant=name, proof=proof))
        flash("Claim added to the queue.")
    return redirect("/")

@app.post("/review/<decision>")
def review(decision):
    reviewer()
    if decision not in ("approved", "rejected"): abort(404)
    c = claims.peek()
    if not c:
        flash("No pending claims."); return redirect("/")
    r = by_id.get(c["item_id"])
    if decision == "approved" and not (r and r["status"] == "open"):
        flash("Item is deleted or already returned. Reject this claim."); return redirect("/")
    claims.dequeue()
    db("UPDATE claims SET status=? WHERE id=?", (decision, c["id"]))
    if decision == "approved":
        r["status"] = "returned"; save(r)
    flash(f"Claim {decision}.")
    return redirect("/")

@app.post("/login")
def login():
    ok = bool(REVIEW_KEY) and secrets.compare_digest(request.form.get("key", "").encode(), REVIEW_KEY.encode())
    session["reviewer"] = ok
    flash("Reviewer signed in." if ok else "Wrong key.")
    return redirect("/")

load()
if __name__ == "__main__":
    app.run()
