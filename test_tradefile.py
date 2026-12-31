from datetime import date
from tradefile import due_date, is_open, report


def test_payment_day_follows_the_clause():
    assert due_date(date(2026, 12, 12)) == date(2027, 1, 11)    # Monday, open
    assert due_date(date(2026, 12, 17)) == date(2027, 1, 15)    # Saturday -> Friday
    assert due_date(date(2026, 12, 18)) == date(2027, 1, 19)    # Sunday, then Monday holiday -> Tuesday
    assert due_date(date(2027, 10, 26)) == date(2027, 11, 24)   # Thanksgiving Thursday -> Wednesday


def test_new_york_closing_days():
    assert not is_open(date(2027, 7, 5))      # 4 July is a Sunday
    assert is_open(date(2027, 6, 18))         # 19 June is a Saturday: the Friday stays open


def test_example_file():
    got = report("cargoes.csv", date(2027, 1, 11))
    per = {}
    for u, t, text in got:
        per.setdefault(t, []).append(text)
    assert "T-101" not in per
    assert any("the contract gives 2027-01-19" in x for x in per["T-102"])
    assert any("outside" in x for x in per["T-103"]) and any("-396,800.00" in x for x in per["T-103"])
    assert "no vessel named" in per["T-104"][0]
    assert "2 day(s) after" in per["T-105"][0]
    assert "late by 4" in per["T-106"][0]


def test_most_urgent_first():
    u = [r[0] for r in report("cargoes.csv", date(2027, 1, 11))]
    assert u == sorted(u)
