---
name: tiktok-shop
description: Set up and run a US TikTok Shop - choose a product and a supply method TikTok allows, check the profit, open the shop, write listings, make shoppable videos, recruit affiliate creators, and do the daily order and shop-health check. Use for "run a TikTok Shop", "sell on TikTok", "TikTok Shop listing", "find creators for my product" or "check my TikTok Shop".
---

# TikTok Shop

Selling happens inside TikTok, so no Shopify store is required. Read `references/rules.md` first:
it holds TikTok's rules with sources. Rules change, so reopen the source page before any decision
that costs money. Covers the US; for another country, look up that country's Seller University.

State lives in `store/state.md` (template in the store-operator skill). That skill's approval rules
and hard limits apply here in full: ask before spending, publishing, messaging or changing an order.

## 1. Supply: decide this first

| Method | Fits TikTok's rules? | Money needed |
|---|---|---|
| Buy 10 to 30 units, ship them yourself | Yes. Default for a first product | Low |
| Own stock kept at a US warehouse, or Fulfilled by TikTok | Yes | Medium, once it sells |
| Product the seller makes | Yes | Varies |
| Supplier ships its own stock per order (Zendrop, CJ and similar) | Unclear. TikTok says outside fulfillment needs the seller to own the stock. Get TikTok Seller Support's answer in writing first | Low, with risk of losing the shop |
| Order from Amazon, Walmart, Temu or AliExpress and send to the buyer | No. TikTok lists it as fraudulent shipping | Do not do it |

A supplier's "TikTok compliant" claim is marketing, not permission from TikTok.

## 2. Product

Use winning-product-finder and trend-check. Prefer: shows its benefit on camera in 3 seconds, light,
not fragile, sells for about $20 to $40, no battery, liquid, skin contact, supplement or baby use.
Check it against the Prohibited Products Policy and for trademarks before buying any.

## 3. Profit per order

    left = price - product - shipping - 6% referral fee - creator commission - returns allowance - ads

Work it with `python3 -m storeteam profit`, at the discounted price people really pay. Postage is the
number people get wrong: USPS Ground Advantage commercial rates effective 2026-10-04 are $7.33 to $8.95
for anything under 1 lb and $8.39 to $13.42 at 2 lb (https://pe.usps.com/text/dmm300/Notice123.htm).
Use a real label quote from Seller Center when there is one; TikTok's price may differ. Reject anything
that does not leave 25% after the creator and before ads. Do not count on a price nobody pays today.

## 4. Open the shop (the person does this)

At https://seller-us.tiktok.com with their own ID, tax and bank details. Names and addresses must
match across documents. Never collect those details in chat and never fill in identity forms.
Then: warehouse and return address, shipping method, and the probation tasks in Seller Center.

## 5. Listing

Draft title, 5 or more original photos, description, variants, weight and size, and price. Every
claim needs proof. Use real photos of the sample. Check TikTok's rules on AI images before using any.

## 6. Videos

Use ugc-ad-studio for scripts and hyperframes or the person's own footage to edit. Filming the real
product in hand beats animation here. Plan one product, three openings, one video a day for two
weeks; then make more of whichever opening gets clicks and orders. Use commercial-use sound only.
No fake reviews, results or countdowns. Posting needs a yes for each video.

## 7. Creators

Offer an affiliate commission that still leaves the target profit. Shortlist small creators who
already post in the niche, draft a personal message for each, and send samples only after a yes on
the total cost. Creators must disclose that they earn from the sale.

## 8. Daily check

1. Orders to ship and each deadline. Warn a full day before any deadline.
2. Late dispatch, valid tracking, on-time delivery and seller-fault cancellation against the limits.
3. Messages, returns and policy warnings, with drafted replies.
4. Orders, sales and estimated profit; best and worst video.
5. One next step.

Numbers come from the connected account or a Seller Center export or screenshot. Never estimate them.

## Connections

- **TikTok Shop for Seller** (official, preferred): custom connector
  `https://open-api.tiktokglobalshop.com/mcp-merchant`, sign-in through Seller Center. Source:
  https://github.com/tiktok/tiktok-shop-plugins. Reads products, stock, orders, fulfillment status,
  sales and campaign eligibility. It changes nothing: the person makes price, stock, listing and
  fulfillment changes in Seller Center, so give them exact text and steps to follow. TikTok's seller
  terms (Seller University id 3443508088129300) require a business-type AI plan that bars training on
  the data; raise this before connecting. Some guides say access is still limited to invited shops.
- Never take a Seller Center password or login code, and never ask to be added as a staff user.
- **AfterShip Channels for TikTok Shop** (connector directory): listings, orders, performance,
  creator search and outreach drafts. Third party; check its price and the access it asks for. It is
  built to sync products from a store such as Shopify, so confirm it suits a TikTok-only shop.
- **TikTok for Business**: paid ads only. Not needed until organic videos have sold something.
- Neither: work from Seller Center exports and screenshots with customer details hidden.
