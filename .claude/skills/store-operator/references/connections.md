# Connections

Checked 2027-01-01 against each company's own pages. Recheck before relying on a limit or price.
The person adds connectors at https://claude.ai/customize/connectors and signs in there.

## Shopify (connector directory, "Shopify")
Source: https://help.shopify.com/en/manual/ai-powered-tools/connecting-ai-tools/shopify-connector-for-claude
- Can create a store before the person has an account, then give a link to save it. Until saved the
  store is password protected, but anyone with its address can change it: do not share the address.
- Can manage products, collections, inventory, discounts and themes; read orders, customers, analytics.
- Cannot issue refunds, cancel or capture orders, process returns, or change plan, payments, taxes
  or domains. The person does those in the Shopify admin.
- Products added to an unsaved store are active straight away. Replace all sample content before selling.

## Zendrop supplier (custom connector)
Source: https://support.zendrop.com/en/articles/15349416-connect-zendrop-mcp-to-your-ai-assistant
- URL: https://app.zendrop.com/mcp/v1
- Can search the catalog, quote shipping, list orders and tracking, show analytics and trigger
  fulfillment after a confirmation. Access can be limited to read-only; start there.
- Free plan exists with limited access; Plus was listed at $79 a month. Do not push an upgrade
  before the product has sold.

## TikTok for Business ads (connector directory, "TikTok for Business")
Source: https://ads.tiktok.com/resources/help/article/about-tiktok-for-business-mcp-server
- Creates, manages and reports on campaigns. Needs a TikTok for Business account.

## Meta ads (custom connector)
Source: https://developers.facebook.com/documentation/ads-commerce/ads-ai-connectors/ads-mcp-server/ads-mcp-server-get-started
- URL: https://mcp.facebook.com/ads
- Meta's guide uses a Meta developer app ID as the OAuth client ID, so setup is harder than TikTok.

## Not used on purpose
- Shopify AI Toolkit plugin: made for developers, and by default it sends usage data to Shopify that
  can include the person's latest message. Only add it for custom theme or app code, opted out first.
