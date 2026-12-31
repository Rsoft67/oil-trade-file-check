# oil-trade-file-check

A trading desk follows many cargoes at once: loading window, vessel, loaded quantity, invoice, documents, payment day. This script reads the open cargoes from one CSV file and writes what to do today, the most urgent first.

```
python tradefile.py cargoes.csv 2027-01-11

today     | T-103 | loaded 10,620 t, contract 10,000 t +/- 5%: outside, ask the trader
today     | T-103 | invoice 6,400,000.00, quantity x price gives 6,796,800.00: -396,800.00 USD
today     | T-104 | no vessel named, loading window opens in 4 days
today     | T-105 | Vessel D arrives 2 day(s) after the loading window: tell the trader
today     | T-106 | payment late by 4 day(s)
this week | T-102 | invoice says due 2027-01-17, the contract gives 2027-01-19
this week | T-102 | missing: certificate of origin (payment due 2027-01-19)
```

The cargoes, vessels and prices are **invented**. Plain Python, nothing to install.

## The payment day

"30 days after the bill of lading" is not always 30 days. The clause used here: if the day is a Sunday or a Monday bank holiday in New York, payment is the next open day; if it is a Saturday or another holiday, payment is the open day before.

`python year.py` applies it to the 365 possible bill of lading dates of 2027: the payment day moves for 113 of them (31.0%): 54 times one day earlier, 59 times one or two days later.

## Limits

- Never tried in a real company. Contracts differ: the clause, the bank and the tolerance must be read in each one.
- Fixed prices only. A price averaged over several days would need the quotations.
- It reads a file and changes nothing.

Four tests: `python -m pytest`
