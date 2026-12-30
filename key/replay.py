"""SQLite event ledger. Each insert decrements stock through a trigger exactly once."""
import sqlite3
def setup(db):
    db.executescript("""
    CREATE TABLE IF NOT EXISTS stock(sku TEXT PRIMARY KEY, qty INTEGER NOT NULL CHECK(qty>=0));
    INSERT OR IGNORE INTO stock VALUES ('CRO',20);
    CREATE TABLE IF NOT EXISTS ledger(id TEXT PRIMARY KEY,sku TEXT NOT NULL,units INTEGER NOT NULL CHECK(units>0));
    CREATE TRIGGER IF NOT EXISTS debit AFTER INSERT ON ledger BEGIN
      UPDATE stock SET qty=qty-new.units WHERE sku=new.sku;
      SELECT CASE WHEN changes()!=1 THEN RAISE(ABORT,'unknown sku') END;
    END;""")
def apply(db,events):
    with db:
        for eid,sku,n in events:
            old = db.execute("SELECT sku,units FROM ledger WHERE id=?",(eid,)).fetchone()
            if old is not None and old != (sku,n):
                raise ValueError("conflicting replay")
            db.execute("INSERT INTO ledger VALUES(?,?,?) ON CONFLICT(id) DO NOTHING",(eid,sku,n))
    return db.execute("SELECT qty FROM stock WHERE sku='CRO'").fetchone()[0]
if __name__ == "__main__":
    conn=sqlite3.connect(":memory:")
    setup(conn)
    events=[("t1","CRO",3),("t2","CRO",2)]
    print(apply(conn,events),apply(conn,events))
