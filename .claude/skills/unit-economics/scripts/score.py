"""Calculate contribution for settled cohorts. No network or third-party imports."""
import argparse
import csv
import json
from decimal import Decimal, InvalidOperation
from pathlib import Path

COUNTS = "placed shipped delivered returned recovered".split()
MONEY = "price unit_cost outbound reverse fees ads".split()
FIELDS = ["cohort", "currency", *COUNTS, *MONEY]


# ISO 4217 List One, 2026-09-17. ROAS is a ratio, independent of currency.
MINOR_UNITS = {code: places for places, codes in {
    0: "BIF CLP DJF GNF ISK JPY KMF KRW PYG RWF UGX UYI VND VUV XAF XOF XPF",
    2: "AED AFN ALL AMD AOA ARS AUD AWG AZN BAM BBD BDT BMD BND BOB BOV BRL BSD BTN BWP BYN BZD CAD CDF CHE CHF CHW CNY COP COU CRC CUP CVE CZK DKK DOP DZD EGP ERN ETB EUR FJD FKP GBP GEL GHS GIP GMD GTQ GYD HKD HNL HTG HUF IDR ILS INR IRR JMD KES KGS KHR KPW KYD KZT LAK LBP LKR LRD LSL MAD MDL MGA MKD MMK MNT MOP MRU MUR MVR MWK MXN MXV MYR MZN NAD NGN NIO NOK NPR NZD PAB PEN PGK PHP PKR PLN QAR RON RSD RUB SAR SBD SCR SDG SEK SGD SHP SLE SOS SRD SSP STN SVC SYP SZL THB TJS TMT TOP TRY TTD TWD TZS UAH USD USN UYU UZS VED VES WST XAD XCD XCG YER ZAR ZMW ZWG",
    3: "BHD IQD JOD KWD LYD OMR TND",
    4: "CLF UYW",
}.items() for code in codes.split()}


def score(row):
    if set(row) != set(FIELDS) or any(not (v or "").strip() for v in row.values()):
        raise ValueError("Supply exactly the documented columns and a value for every field")
    currency = row["currency"].strip().upper()
    if currency not in MINOR_UNITS:
        raise ValueError("Use an ISO 4217 currency code with defined minor units")
    try:
        nums = {k: Decimal(row[k]) for k in COUNTS + MONEY}
    except InvalidOperation as exc:
        raise ValueError("Invalid number") from exc
    if any(not v.is_finite() or v < 0 or v > 10**12 for v in nums.values()):
        raise ValueError("Expected finite, non-negative inputs up to 1 trillion")
    if any(nums[k] != int(nums[k]) for k in COUNTS):
        raise ValueError("Order counts must be integers")
    placed, shipped, delivered, returned, recovered = (int(nums[k]) for k in COUNTS)
    if not (placed > 0 and placed >= shipped >= delivered >= returned):
        raise ValueError("Require placed > 0 and placed >= shipped >= delivered >= returned")
    kept = delivered - returned
    reverse_count = shipped - kept
    if recovered > reverse_count:
        raise ValueError("Recovered units exceed failed and returned orders")
    price, cost, outbound, reverse, fees, ads = (nums[k] for k in MONEY)
    sales = kept * price
    variable = (shipped - recovered) * cost + shipped * outbound + reverse_count * reverse + fees
    before = sales - variable

    def amount(x):
        return format(x, f".{MINOR_UNITS[currency]}f")

    def ratio(x):
        return format(x, ".2f") if x is not None else None

    return dict(cohort=row["cohort"], currency=currency, kept=kept,
                placed_roas=ratio(placed * price / ads if ads else None),
                kept_roas=ratio(sales / ads if ads else None),
                sales=amount(sales), variable_cost=amount(variable),
                break_even_cpa=amount(before / placed), actual_cpa=amount(ads / placed),
                contribution=amount(before - ads))


def read(path):
    with Path(path).open(encoding="utf-8-sig", newline="") as f:
        reader = csv.DictReader(f)
        if sorted(reader.fieldnames or []) != sorted(FIELDS):
            raise ValueError("Header mismatch. See references/model.md")
        result = []
        for row in reader:
            try:
                result.append(score(row))
            except ValueError as exc:
                raise ValueError(f"Line {reader.line_num}: {exc}") from exc
        if not result:
            raise ValueError("No cohorts")
        return result


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("csv")
    p.add_argument("--json", action="store_true")
    args = p.parse_args()
    try:
        rows = read(args.csv)
    except (ValueError, OSError, csv.Error) as exc:
        p.error(str(exc))
    if args.json:
        print(json.dumps(rows, ensure_ascii=True, indent=2))
    else:
        for r in rows:
            def display(value):
                if r["currency"] != "USD":
                    return value
                return "-$" + value[1:] if value.startswith("-") else "$" + value
            print(f"{ascii(r['cohort'])} ({r['currency']}) | kept {r['kept']} | "
                  f"placed ROAS {r['placed_roas'] or 'n/a'} | kept ROAS {r['kept_roas'] or 'n/a'} | "
                  f"CPA {display(r['actual_cpa'])} | break-even CPA {display(r['break_even_cpa'])} | "
                  f"contribution {display(r['contribution'])}")
