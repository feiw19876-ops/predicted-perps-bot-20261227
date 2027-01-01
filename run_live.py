"""Paper-only live runner for predicted.gg. No real money."""
import json
import os
import time
import urllib.request
import urllib.error

BASE = "https://predicted.gg/v1"
ASSET_CLASS = "crypto"
ALLOWED_SYMBOLS = {"BTC-PERP.HYPERLIQUID", "ETH-PERP.HYPERLIQUID"}
DAILY_STOP_PCT = 2.0
TOTAL_STOP_PCT = 5.0
STARTING_EQUITY = 100000.0


def call(method, path, key, body=None):
    for attempt in range(3):
        data = json.dumps(body).encode() if body is not None else None
        req = urllib.request.Request(
            BASE + path, method=method, data=data,
            headers={"Authorization": f"Bearer {key}", "Content-Type": "application/json"})
        try:
            with urllib.request.urlopen(req, timeout=30) as r:
                return r.status, json.loads(r.read() or b"{}")
        except urllib.error.HTTPError as e:
            if e.code in (429, 503) and attempt < 2:
                time.sleep(5 * (attempt + 1))
                continue
            return e.code, json.loads(e.read() or b"{}")
    return 0, {}


def guard(equity):
    pnl_pct = (equity - STARTING_EQUITY) / 1000.0
    if pnl_pct <= -DAILY_STOP_PCT or pnl_pct <= -TOTAL_STOP_PCT:
        return "STOP"
    return "OK"


def validate(order):
    if order.get("side") not in ("buy", "sell"):
        return "side must be buy or sell"
    if order.get("symbol") not in ALLOWED_SYMBOLS:
        return "symbol must be BTC-PERP.HYPERLIQUID or ETH-PERP.HYPERLIQUID"
    if "qty" not in order and "notional" not in order:
        return "order needs qty or notional"
    return None


def main():
    orders = json.loads(os.environ.get("ORDERS_JSON", "[]"))
    commit8 = os.environ.get("COMMIT8", "00000000")
    n_start = int(os.environ.get("N_START", "1"))

    for idx, o in enumerate(orders):
        err = validate(o)
        if err:
            print(f"invalid order {idx}: {err}")
            return

    if os.environ.get("PREDICTED_LIVE") != "1":
        print("dry-run", ASSET_CLASS, len(orders), "orders planned")
        for i, o in enumerate(orders):
            print(f"mf1.{commit8}.{n_start + i}", o)
        return

    key = os.environ["CT_API_KEY"]
    status, account = call("GET", "/account", key)
    equity = float(account.get("equity", 0))
    print("account", status, "equity", equity, "guard", guard(equity))
    if guard(equity) != "OK":
        return

    for i, o in enumerate(orders):
        symbol = o["symbol"]
        if symbol not in ALLOWED_SYMBOLS:
            print(f"mf1.{commit8}.{n_start + i}", symbol, "skipped: symbol not allowed")
            continue
        client_order_id = f"mf1.{commit8}.{n_start + i}"
        body = {
            "client_order_id": client_order_id,
            "asset_class": ASSET_CLASS,
            "side": o["side"],
            "symbol": symbol,
            "type": o.get("type", "market"),
            "time_in_force": "gtc",
        }
        for field in ("qty", "notional", "limit_price"):
            if field in o:
                body[field] = str(o[field])
        status, resp = call("POST", "/orders", key, body)
        order = resp.get("order", resp)
        print(client_order_id, symbol, o["side"], "status", status,
              "order_status", order.get("status"),
              "filled_qty", order.get("filled_qty"))


if __name__ == "__main__":
    main()
