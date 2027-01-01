# Settled order model

Use one currency, one fixed selling price and one unit or fixed bundle per order in each row. Compare cohorts with the same observation window after delivery, refunds and collection settle. Do not feed pending orders into this model. For scenario planning, use whole hypothetical counts and label them.

```csv
cohort,currency,placed,shipped,delivered,returned,recovered,price,unit_cost,outbound,reverse,fees,ads
Demo,USD,100,90,55,5,35,20,8,3,1.5,20,500
```

Run `python scripts/score.py cohorts.csv --json` from the installed unit-economics directory. Use anonymized cohort labels. No customer records are needed.

| Field | Meaning |
|---|---|
| cohort, currency | Unique label and three-letter currency. No FX conversion |
| placed | All valid orders attributed to the spend, including cancellations |
| shipped | Orders dispatched, including later refusals |
| delivered | Orders reaching the buyer, including later returns |
| returned | Delivered orders subsequently fully returned and refunded |
| recovered | Failed or returned units recovered at full cost through resale inventory or supplier credit |
| price | Collected selling price per kept order after discounts, excluding taxes passed through |
| unit_cost | Landed cost per shipped unit before customer delivery |
| outbound | Packing and outbound shipping cost per dispatch |
| reverse | Average reverse cost per failed or returned shipment, including those with zero charge |
| fees | Total other variable costs across the cohort including payment fees, unrecovered refund costs and cancellation charges |
| ads | Total acquisition spend for the cohort |

Kept = delivered − returned. All non-kept orders are assumed to have zero retained revenue. Unshipped units incur no inventory cost. Unrecovered dispatched units incur full cost.

Variable cost = (shipped − recovered) × unit cost + shipped × outbound + (shipped − kept) × reverse + fees.

Contribution = kept × price − variable cost − ads. Break-even CPA = (kept × price − variable cost) / placed. A negative value means losses even with free acquisition. CPA here always uses placed orders.

Placed ROAS uses theoretical gross placed value. Kept ROAS uses collected sales. Both divide by ads and are undefined with zero spend. These are model outputs and may differ from platform reporting. Money uses the currency’s minor units with half-even rounding. ROAS keeps two decimals. The browser and CLI use the [ISO 4217 list](https://www.six-group.com/dam/download/financial-information/data-center/iso-currrency/lists/list-one.xml) dated 2026-09-17, covering 165 codes with numeric minor units. USD is the example currency. Each CSV row needs a currency code. No exchange rates are applied.

This model excludes overhead, financing and income tax. It does not handle mixed baskets, partial refunds, unpaid delivered orders, multiple currencies in a row or timing of cash receipts. Reconcile those separately. Avoid double-counting costs already inside unit cost or fees.
