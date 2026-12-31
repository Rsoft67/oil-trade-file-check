"""Reads the open cargoes of an oil trading desk and says what to do today, the most urgent first.

usage: python tradefile.py cargoes.csv 2027-01-11
"""
import csv
import sys
from datetime import date, timedelta

DOCS = ("bill of lading", "certificate of quality", "certificate of quantity", "certificate of origin")


def ny_holidays(year):
    """Days when the Federal Reserve Bank of New York is closed (a Saturday holiday is not moved)."""
    def nth(month, weekday, n):
        d = date(year, month, 1)
        return d + timedelta((weekday - d.weekday()) % 7 + 7 * (n - 1))
    last_monday_may = date(year, 5, 31) - timedelta(date(year, 5, 31).weekday())
    days = [date(year, 1, 1), nth(1, 0, 3), nth(2, 0, 3), last_monday_may, date(year, 6, 19), date(year, 7, 4),
            nth(9, 0, 1), nth(10, 0, 2), date(year, 11, 11), nth(11, 3, 4), date(year, 12, 25)]
    return {d + timedelta(1) if d.weekday() == 6 else d for d in days if d.weekday() != 5}


def is_open(d):
    return d.weekday() < 5 and d not in ny_holidays(d.year)


def due_date(bl_date, days=30):
    """Payment day: Sunday or a Monday holiday -> next open day; Saturday or another holiday -> day before."""
    d = bl_date + timedelta(days)
    step = 1 if d.weekday() in (6, 0) else -1
    while not is_open(d):
        d += timedelta(step)
    return d


def day(text):
    return date.fromisoformat(text) if text else None


def check(c, today):
    """List of (urgency, text) for one cargo. Urgency 0 = today, 1 = this week, 2 = to watch."""
    out = []
    start, end, eta, bl = (day(c[k]) for k in ("laycan_start", "laycan_end", "eta", "bl_date"))
    if not bl:
        if not c["vessel"]:
            left = (start - today).days
            out.append((0 if left <= 5 else 1, f"no vessel named, loading window opens in {left} days"))
        elif eta > end:
            out.append((0, f"{c['vessel']} arrives {(eta - end).days} day(s) after the loading window: tell the trader"))
        return out
    contract, tol, loaded = float(c["contract_mt"]), float(c["tolerance_pct"]), float(c["bl_mt"])
    if abs(loaded - contract) > contract * tol / 100 + 1e-6:
        out.append((0, f"loaded {loaded:,.0f} t, contract {contract:,.0f} t +/- {tol:g}%: outside, ask the trader"))
    due = due_date(bl, int(c["pay_days"]))
    if c["paid"] == "yes":
        return out
    if c["invoice_usd"]:
        right = round(loaded * float(c["price_usd"]), 2)
        gap = float(c["invoice_usd"]) - right
        if abs(gap) >= 0.01:
            out.append((0, f"invoice {float(c['invoice_usd']):,.2f}, quantity x price gives {right:,.2f}: {gap:+,.2f} USD"))
        if day(c["invoice_due"]) != due:
            out.append((1, f"invoice says due {c['invoice_due']}, the contract gives {due}"))
    else:
        out.append((1, f"invoice not issued, payment due {due}"))
    got = [x.strip() for x in c["documents"].split("|")]
    missing = [x for x in DOCS if x not in got]
    if missing:
        left = (due - today).days
        out.append((0 if left <= 5 else 1, f"missing: {', '.join(missing)} (payment due {due})"))
    if today > due:
        out.append((0, f"payment late by {(today - due).days} day(s)"))
    return out


def report(path, today):
    with open(path, encoding="utf-8") as f:
        rows = [(u, c["trade"], t) for c in csv.DictReader(f) for u, t in check(c, today)]
    return sorted(rows, key=lambda r: r[0])


if __name__ == "__main__":
    for u, trade, text in report(sys.argv[1], date.fromisoformat(sys.argv[2])):
        print(f"{('today', 'this week', 'to watch')[u]:<9} | {trade} | {text}")
