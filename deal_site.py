# ::ILANG [TYPE:python-module][ROLE:verified-deal-pages]
# ::RULE{only offer when current regular price exceeds promo for same named plan}
# ::BOUNDARY{never:invent price, inventory, dates, affiliate approvals}
"""One verified VPS discount per provider + model + currency."""
from collections import defaultdict
from decimal import Decimal
from html import escape
import re
from pricing_sources import money
from seo_helpers import breadcrumbs, expired, jsonld, valid_expiry
from template_engine import render


def e(value):
    return escape(str(value if value is not None else ""), quote=True)


def provider_slug(value):
    return re.sub(r'-+', '-', re.sub(r'[^a-z0-9]+', '-', value.lower())).strip('-')

def valid_offers(records, providers):
    allowed = {p["name"] for p in providers}
    seen, verified = set(), []
    for item in records:
        if not isinstance(item, dict):
            continue
        required = ("id", "provider", "plan", "regular_monthly_usd",
                    "promo_monthly_usd", "savings_monthly_usd", "source_url",
                    "offer_url", "verified_at", "contract_note", "pricing_note",
                    "memory", "disk", "vcpus")
        if any(not isinstance(item.get(k), str) or not item[k] for k in required):
            continue
        if (item["provider"] not in allowed
                or item.get("price_type") != "verified_discount"
                or item.get("currency") != "USD"
                or any(c not in "abcdefghijklmnopqrstuvwxyz0123456789-" for c in item["id"])
                or not item["id"].startswith(provider_slug(item["provider"]) + "-")
                or any(not item[k].startswith("https://") for k in ("source_url", "offer_url"))
                or (item.get('valid_until') and not valid_expiry(item['valid_until']))
                or expired(item)):
            continue
        old, new, saving = (money(item[k]) for k in (
            "regular_monthly_usd", "promo_monthly_usd", "savings_monthly_usd"))
        if old is None or new is None or saving is None or not new < old or old-new != saving:
            continue
        months, pct = item.get("promo_months"), item.get("discount_percent")
        if type(months) is not int or not 1 <= months <= 48 or type(pct) is not int:
            continue
        calculated = int(((old-new)*Decimal(100)/old).quantize(Decimal("1")))
        if calculated != pct:
            continue
        # No duplicate display even if a future scraper accidentally assigns
        # different IDs to the same provider/model/currency.
        key = (item["provider"], item["plan"], item["currency"])
        if key in seen:
            continue
        seen.add(key)
        verified.append(item)
    return verified


def route_for(item):
    return f'deals/{item["id"]}/'


def short_card(item):
    return (
        f'<article class="card"><div class="eyebrow">{e(item["provider"])} · Verified discount</div>'
        f'<h2><a href="/{route_for(item)}">{e(item["plan"])}</a></h2>'
        f'<p><del>&#36;{e(item["regular_monthly_usd"])}/mo</del>'
        f' &nbsp; <strong>&#36;{e(item["promo_monthly_usd"])}/mo</strong>'
        f' &nbsp; <strong>Save {e(item["discount_percent"])}%</strong></p>'
        f'<p>{e(item["contract_note"])}</p>'
        f'<p>Renewal: {("$"+e(item["renewal_monthly_usd"])+"/mo") if item.get("renewal_monthly_usd") else "Check renewal at checkout"} · Source checked {e(item["verified_at"][:10])}</p>'
        f'<p>{e(item["memory"])} · {e(item["disk"])}</p>'
        f'<div class="actions"><a href="/{route_for(item)}">See verified saving and conditions</a></div></article>'
    )


def _renewal_increase_html(item):
    promo = money(item["promo_monthly_usd"])
    renewal = money(item.get("renewal_monthly_usd"))
    if promo is None or promo <= 0 or renewal is None or renewal <= promo:
        return ""

    increase = (renewal - promo).quantize(Decimal("0.01"))
    percent = int(((renewal - promo) * Decimal(100) / promo).quantize(Decimal("1")))
    return (
        f'<p>After the introductory period, the published renewal rate is '
        f'<strong>&#36;{e(item["renewal_monthly_usd"])}/mo</strong> — '
        f'&#36;{increase:.2f}/mo more ({percent}% higher than the introductory monthly equivalent).</p>'
    )


def _provider_plan_comparison(current, offers):
    if len(offers) < 2:
        return ""

    ordered = sorted(
        offers,
        key=lambda offer: (
            money(offer["promo_monthly_usd"]) or Decimal("Infinity"),
            offer["plan"].lower(),
        ),
    )
    rows = []
    for offer in ordered:
        if offer["id"] == current["id"]:
            plan = f'<strong>{e(offer["plan"])}</strong><br><small>Current page</small>'
        else:
            plan = f'<a href="/{route_for(offer)}">{e(offer["plan"])}</a>'

        specs = " · ".join(
            e(offer[key]) for key in ("vcpus", "memory", "disk")
        )
        upfront = (
            f'&#36;{e(offer["upfront_usd"])} prepaid'
            if offer.get("upfront_usd")
            else "Not separately stated"
        )
        renewal = (
            f'&#36;{e(offer["renewal_monthly_usd"])}/mo'
            if offer.get("renewal_monthly_usd")
            else "Not published in checked source"
        )
        rows.append(
            "<tr>"
            f'<td style="padding:10px;border-bottom:1px solid #e2e5e9">{plan}</td>'
            f'<td style="padding:10px;border-bottom:1px solid #e2e5e9;white-space:nowrap">'
            f'&#36;{e(offer["promo_monthly_usd"])}/mo</td>'
            f'<td style="padding:10px;border-bottom:1px solid #e2e5e9">{specs}</td>'
            f'<td style="padding:10px;border-bottom:1px solid #e2e5e9;white-space:nowrap">'
            f'{offer["promo_months"]} months</td>'
            f'<td style="padding:10px;border-bottom:1px solid #e2e5e9">{upfront}</td>'
            f'<td style="padding:10px;border-bottom:1px solid #e2e5e9;white-space:nowrap">{renewal}</td>'
            f'<td style="padding:10px;border-bottom:1px solid #e2e5e9">{e(offer["contract_note"])}</td>'
            "</tr>"
        )

    return (
        f'<section class="card"><h2>Compare {e(current["provider"])} plans</h2>'
        '<p>Compare verified introductory monthly equivalents, resources, billing conditions '
        'and published renewal rates. “Not separately stated” does not mean there is no upfront charge; '
        'confirm the checkout total before ordering.</p>'
        '<div style="overflow-x:auto"><table style="width:100%;border-collapse:collapse;text-align:left">'
        '<thead><tr><th scope="col">Plan</th><th scope="col">Intro rate</th>'
        '<th scope="col">Resources</th><th scope="col">Promo period</th>'
        '<th scope="col">First-term payment</th><th scope="col">Renewal</th>'
        '<th scope="col">Billing condition</th></tr></thead>'
        f'<tbody>{"".join(rows)}</tbody></table></div></section>'
    )


def build_deals(items, page, save, brand, base="", affiliate_links=None):
    affiliate_links = affiliate_links or {}
    routes, grouped = [], defaultdict(list)
    for item in items:
        grouped[item["provider"]].append(item)

    for item in items:
        route = route_for(item)
        routes.append(route)
        old, current, saved = (item[k] for k in (
            "regular_monthly_usd", "promo_monthly_usd", "savings_monthly_usd"))
        title = f'{item["provider"]} {item["plan"]}: save {item["discount_percent"]}% for {item["promo_months"]} months | {brand}'
        desc = (f'{item["provider"]} {item["plan"]}: verified USD {current}/mo introductory rate '
                f'for {item["promo_months"]} months. Compare resources, first-term payment and renewal. '
                f'Checked {item["verified_at"][:10]}.')
        renewal = (f'<p>Advertised renewal: &#36;{e(item["renewal_monthly_usd"])}/month after the initial term.</p>'
                   if item.get("renewal_monthly_usd") else
                   '<p>Post-promotion rate: not published in the checked source; confirm the official checkout before purchase.</p>')
        renewal += _renewal_increase_html(item)
        upfront = (
            f'<p><strong>Total first-term payment:</strong> &#36;{e(item["upfront_usd"])} prepaid '
            f'for {item["promo_months"]} months (effective &#36;{e(item["promo_monthly_usd"])}/month before taxes).</p>'
            if item.get("upfront_usd") else ''
        )
        provider_plans_html = _provider_plan_comparison(item, grouped[item["provider"]])
        offer_schema = {
            "@type": "Offer", "price": current,
            "priceCurrency": item["currency"], "url": item["offer_url"],
            "seller": {"@type": "Organization", "name": item["provider"]},
        }
        # These are optional, and must never be invented.
        date = valid_expiry(item.get("valid_until"))
        if date:
            offer_schema["priceValidUntil"] = date
        if item.get("availability") in (
                "https://schema.org/InStock", "https://schema.org/OutOfStock",
                "https://schema.org/LimitedAvailability"):
            offer_schema["availability"] = item["availability"]
        structured = jsonld({
            "@context": "https://schema.org", "@type": "Product",
            "name": item["plan"],
            "brand": {"@type": "Brand", "name": item["provider"]},
            "description": desc, "offers": offer_schema,
        })
        if base:
            structured += breadcrumbs(base, [
                ("Home", ""), (item["provider"], f'providers/{provider_slug(item["provider"])}/'),
                (item["plan"], route),
            ])
        affiliate_url = affiliate_links.get(item['provider'], '')
        if affiliate_url and not affiliate_url.startswith('https://'):
            raise ValueError('Affiliate links must be explicit HTTPS URLs')
        checkout_url = affiliate_url or item['offer_url']
        checkout_label = ('Check current price with provider (affiliate link) ↗'
                          if affiliate_url else 'Check current price with provider ↗')
        checkout_rel = 'nofollow sponsored noopener noreferrer' if affiliate_url else 'noopener noreferrer'
        body = render(
            "deal.html",
            verified_at=e(item["verified_at"]), provider=e(item["provider"]),
            plan=e(item["plan"]), regular_price=e(old), promo_price=e(current),
            saving=e(saved), saving_percent=e(item["discount_percent"]),
            contract_note=e(item["contract_note"]), promo_months=e(item["promo_months"]),
            upfront_html=upfront, renewal_html=renewal, pricing_note=e(item["pricing_note"]),
            vcpus=e(item["vcpus"]), memory=e(item["memory"]), disk=e(item["disk"]),
            transfer=e(item.get("transfer", "Check provider terms")),
            region=e(item.get("region", "Choose in checkout")),
            source_url=e(item["source_url"]), offer_url=e(checkout_url),
            checkout_label=e(checkout_label), checkout_rel=e(checkout_rel),
            provider_plans_html=provider_plans_html,
            structured_data=structured,
        )
        save(route + "index.html", page(title, desc, body, route))
    return routes, grouped, "".join(short_card(item) for item in items)