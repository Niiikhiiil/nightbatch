"""Local overnight print-capacity exchange. Python standard library only."""
import json
import sqlite3
import threading
from datetime import datetime, timedelta, timezone
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

DB = Path(__file__).with_name("nightbatch.db")
FEE = 10
STOCKS = ("A5 matte 170gsm", "A6 matte 300gsm", "A4 gloss 130gsm")

def now():
    return datetime.now(timezone.utc).isoformat()

def connect():
    db = sqlite3.connect(DB, timeout=15)
    db.row_factory = sqlite3.Row
    return db

def initialize():
    with connect() as db:
        db.executescript("""
        CREATE TABLE IF NOT EXISTS slots(id INTEGER PRIMARY KEY, shop TEXT, city TEXT, stock TEXT, capacity INTEGER, cost INTEGER, minimum INTEGER, ready TEXT, status TEXT DEFAULT 'open');
        CREATE TABLE IF NOT EXISTS orders(id INTEGER PRIMARY KEY, buyer TEXT, city TEXT, stock TEXT, quantity INTEGER, budget INTEGER, deadline TEXT, status TEXT DEFAULT 'waiting', slot_id INTEGER, price INTEGER);
        CREATE TABLE IF NOT EXISTS batches(id INTEGER PRIMARY KEY, slot_id INTEGER UNIQUE, total INTEGER, fee INTEGER, payout INTEGER, created TEXT);
        CREATE TABLE IF NOT EXISTS settings(id INTEGER PRIMARY KEY, enabled INTEGER);
        INSERT OR IGNORE INTO settings VALUES(1,1);
        """)
        if not db.execute("SELECT 1 FROM slots").fetchone():
            ready = (datetime.now(timezone.utc)+timedelta(hours=10)).isoformat()
            due = (datetime.now(timezone.utc)+timedelta(hours=16)).isoformat()
            db.executemany("INSERT INTO slots(shop,city,stock,capacity,cost,minimum,ready) VALUES(?,?,?,?,?,?,?)", [
                ("Ink & Paper Studio","Pune",STOCKS[0],1000,3,300,ready),
                ("Pressline Collective","Pune",STOCKS[1],800,4,400,ready),
                ("Midnight Printworks","Mumbai",STOCKS[2],1500,2,450,ready)])
            db.executemany("INSERT INTO orders(buyer,city,stock,quantity,budget,deadline) VALUES(?,?,?,?,?,?)", [
                ("Olive Cafe","Pune",STOCKS[0],300,1800,due),
                ("Studio North","Pune",STOCKS[0],250,1500,due),
                ("Bloom Events","Pune",STOCKS[1],200,1400,due),
                ("Local Market","Mumbai",STOCKS[2],400,1800,due)])

def match():
    """Reserve compatible orders atomically. All monetary values are whole INR."""
    with connect() as db:
        db.execute("BEGIN IMMEDIATE")
        count = 0
        db.execute("UPDATE orders SET status='expired' WHERE status='waiting' AND deadline<=?", (now(),))
        db.execute("UPDATE slots SET status='expired' WHERE status='open' AND ready<=?", (now(),))
        for slot in db.execute("SELECT * FROM slots WHERE status='open' ORDER BY ready,id").fetchall():
            orders = db.execute("SELECT * FROM orders WHERE status='waiting' AND city=? COLLATE NOCASE AND stock=? AND deadline>=? ORDER BY deadline,id", (slot["city"],slot["stock"],slot["ready"])).fetchall()
            selected, units, total = [], 0, 0
            for order in orders:
                price = (order["quantity"] * slot["cost"] * 100 + 89)//90
                if units + order["quantity"] <= slot["capacity"] and price <= order["budget"]:
                    selected.append((order["id"],price))
                    units += order["quantity"]
                    total += price
            if len(selected)<2:
                continue
            fee = total * FEE // 100
            if total-fee < units*slot["cost"]+slot["minimum"]:
                # Buyers can share a fixed setup margin, within their stated budgets.
                extra = (units*slot["cost"]+slot["minimum"])*100//90+1-total
                revised = []
                for order_id, price in selected:
                    budget = next(o["budget"] for o in orders if o["id"]==order_id)
                    increase = min(extra, budget-price)
                    revised.append((order_id,price+increase))
                    extra -= increase
                if extra>0:
                    continue
                selected = revised
                total = sum(price for _,price in selected)
                fee = total*FEE//100
            db.execute("INSERT INTO batches(slot_id,total,fee,payout,created) VALUES(?,?,?,?,?)",(slot["id"],total,fee,total-fee,now()))
            db.execute("UPDATE slots SET status='booked' WHERE id=?",(slot["id"],))
            db.executemany("UPDATE orders SET status='booked',slot_id=?,price=? WHERE id=?",[(slot["id"],price,oid) for oid,price in selected])
            count+=1
        return count

def state():
    with connect() as db:
        return {**{table:[dict(row) for row in db.execute(f"SELECT * FROM {table} ORDER BY id DESC")] for table in ("slots","orders","batches")}, "enabled":bool(db.execute("SELECT enabled FROM settings").fetchone()[0])}

def worker():
    while not threading.Event().wait(15):
        try:
            if state()["enabled"]:
                match()
        except sqlite3.Error as exc:
            print(exc, flush=True)

def validate(data, keys):
    values=[]
    for key in keys:
        value=data[key]
        if key in ("capacity","cost","minimum","quantity","budget"):
            if type(value) is not int or not 1<=value<=1000000:
                raise ValueError(f"Invalid {key}")
        elif key in ("ready","deadline"):
            parsed=datetime.fromisoformat(value)
            if parsed.tzinfo is None or parsed<=datetime.now(timezone.utc):
                raise ValueError("Choose a future date and time")
            value=parsed.astimezone(timezone.utc).isoformat()
        elif not isinstance(value,str) or not value.strip() or len(value)>100:
            raise ValueError(f"Invalid {key}")
        elif key=="stock" and value not in STOCKS:
            raise ValueError("Unsupported stock")
        else:
            value=value.strip()
        values.append(value)
    return values

class Handler(BaseHTTPRequestHandler):
    def send_json(self, data, status=200):
        payload=json.dumps(data).encode()
        self.send_response(status)
        self.send_header("Content-Type","application/json")
        self.send_header("Content-Length",str(len(payload)))
        self.end_headers()
        self.wfile.write(payload)

    def do_GET(self):
        if self.path=="/api/state":
            self.send_json(state())
        else:
            self.send_json({"error":"Not found"},404)

    def do_POST(self):
        try:
            n=int(self.headers.get("Content-Length",0))
            if not 0<=n<=16000:
                raise ValueError("Invalid request size")
            data=json.loads(self.rfile.read(n) or b"{}")
            if self.path=="/api/match":
                self.send_json({"matched":match()})
                return
            with connect() as db:
                if self.path=="/api/slots":
                    keys=("shop","city","stock","capacity","cost","minimum","ready")
                    db.execute("INSERT INTO slots(shop,city,stock,capacity,cost,minimum,ready) VALUES(?,?,?,?,?,?,?)",validate(data,keys))
                elif self.path=="/api/orders":
                    keys=("buyer","city","stock","quantity","budget","deadline")
                    db.execute("INSERT INTO orders(buyer,city,stock,quantity,budget,deadline) VALUES(?,?,?,?,?,?)",validate(data,keys))
                elif self.path=="/api/settings":
                    if type(data["enabled"]) is not bool:
                        raise ValueError("Expected boolean")
                    db.execute("UPDATE settings SET enabled=?",(int(data["enabled"]),))
                else:
                    self.send_json({"error":"Not found"},404)
                    return
            self.send_json(state())
        except (ValueError, KeyError, TypeError) as exc:
            self.send_json({"error":str(exc)},400)

if __name__=="__main__":
    initialize()
    threading.Thread(target=worker,daemon=True).start()
    print("Nightbatch API on http://127.0.0.1:8787",flush=True)
    ThreadingHTTPServer(("127.0.0.1",8787),Handler).serve_forever()
