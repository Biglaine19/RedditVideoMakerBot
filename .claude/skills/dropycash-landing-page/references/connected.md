# Using the connected DropyCash plugin

The public skill contains instructions only. Installing it does not connect your store or grant account access. When the plugin is unavailable, offer an offline preview and explain which live checks remain.

1. Read the active seller, current generation standard and tool schemas. Resolve an approved request number using get_approved_product, or a seller catalog ID using get_product. Verify variant, photos, offers, language, price, shipping, return terms and inventory. Do not guess acquisition costs from recommended prices.
2. Follow the current plugin language rules. At the time of writing the seller workflow accepts French or Modern Standard Arabic. Keep the English USD example offline or on a demo site. Do not silently translate or change a configured offer.
3. Register the six approved images through the seller’s authorized asset workflow. Review each accessible asset and preserve its order. Do not publish private asset URLs or copy another seller’s material into a shared example.
4. When authorized to save a draft, use create_chatgpt_landing_page_draft for a new page or update_landing_page for an explicitly specified draft. Follow the live schema. The full document belongs in content.customDocument with content.sections set to an empty array. Include the native checkout CSS from the connected plugin. Never upload the standalone demo form or its scripts to a seller page.
5. Use two editable CTA buttons with data-dropycash-cta="true" and exactly one empty marker after the sixth scene.

```html
<div class="sr-checkout" data-dropycash-checkout="true"></div>
```

DropyCash mounts the form. No custom order handler, editable payment endpoint, external tracker or substitute checkout belongs in this document. Retrieve the draft and inspect the actual rendered preview at 360 and 390 pixels. Verify that the offer, variants, customer fields, total and payment note match the configuration. A successful save alone does not establish a working checkout.

If the renderer cannot be inspected, say so. Stop at an unpublished draft unless the seller separately requests publication.
