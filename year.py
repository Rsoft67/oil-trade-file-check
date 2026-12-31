"""One real count: every bill of lading date of 2027, payment 30 days later. How often does the payment day move?"""
from collections import Counter
from datetime import date, timedelta
from tradefile import due_date
moves = Counter()
for i in range(365):
    bl = date(2027, 1, 1) + timedelta(i)
    moves[(due_date(bl) - (bl + timedelta(30))).days] += 1
moved = sum(n for k, n in moves.items() if k)
print(dict(sorted(moves.items())), "moved", moved, "of 365 =", round(100 * moved / 365, 1), "%")
