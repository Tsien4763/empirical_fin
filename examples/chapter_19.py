import json
import sqlite3
from datetime import datetime, timezone

conn = sqlite3.connect(":memory:")
conn.row_factory = sqlite3.Row
conn.executescript("""
CREATE TABLE prices(symbol TEXT NOT NULL, ts TEXT NOT NULL, close REAL NOT NULL,
                    PRIMARY KEY(symbol, ts));
CREATE INDEX ix_prices_symbol_ts ON prices(symbol, ts);
CREATE TABLE fundamentals(symbol TEXT NOT NULL, period TEXT NOT NULL,
                          available_at TEXT NOT NULL, revision INTEGER NOT NULL,
                          value REAL NOT NULL,
                          PRIMARY KEY(symbol, period, available_at, revision));
CREATE INDEX ix_fundamental_pit ON fundamentals(symbol, available_at, period);
""")
conn.executemany("INSERT INTO prices VALUES (?, ?, ?)", [
    ("AAA", "2024-04-25T15:59:00Z", 100.0),
    ("AAA", "2024-04-25T16:01:00Z", 101.0),
    ("BBB", "2024-04-25T16:01:00Z", 50.0)])
conn.executemany("INSERT INTO fundamentals VALUES (?, ?, ?, ?, ?)", [
    ("AAA", "2023-12-31", "2024-02-15T16:00:00Z", 1, 90),
    ("AAA", "2024-03-31", "2024-04-25T16:00:05Z", 1, 120),
    ("AAA", "2024-03-31", "2024-05-10T16:00:00Z", 2, 110)])
conn.commit()

def utc_string(value):
    dt = datetime.strptime(value, "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=timezone.utc)
    return dt.strftime("%Y-%m-%dT%H:%M:%SZ")

def get_pit_fundamental(symbol, asof):
    if not isinstance(symbol, str) or not symbol or len(symbol) > 20:
        raise ValueError("invalid symbol")
    asof = utc_string(asof)
    row = conn.execute("""
        SELECT symbol, period, available_at, revision, value FROM fundamentals
        WHERE symbol = ? AND available_at <= ?
        ORDER BY period DESC, available_at DESC, revision DESC LIMIT 1
    """, (symbol, asof)).fetchone()
    return dict(row) if row else None

def call_tool(request):
    try:
        if request.get("name") != "get_pit_fundamental":
            raise ValueError("unknown tool")
        args = request["arguments"]
        result = get_pit_fundamental(args["symbol"], args["asof"])
        return {"ok": True, "data": result, "source": "local_simulation"}
    except (KeyError, TypeError, ValueError) as exc:
        return {"ok": False, "error": str(exc)}

for asof in ["2024-04-25T16:00:03Z", "2024-04-25T16:00:06Z"]:
    req = {"name": "get_pit_fundamental", "arguments": {"symbol": "AAA", "asof": asof}}
    print(json.dumps(call_tool(req), ensure_ascii=False))
plan = conn.execute("EXPLAIN QUERY PLAN SELECT * FROM prices WHERE symbol=? AND ts>=? AND ts<?",
                    ("AAA", "2024-04-25T00:00:00Z", "2024-04-26T00:00:00Z")).fetchall()
print("Query plan:", [tuple(row) for row in plan])
conn.close()
