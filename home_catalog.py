"""Price-first homepage using only the already validated official-source data."""
from decimal import Decimal
from html import escape
from pricing_pages import rows_of, slug
from deal_site import route_for

def e(x):
    return escape(str(x if x is not None else ''), quote=True)

def money(value, currency):
    return ('€' if currency == 'EUR' else '$') + e(value)

def checked(value):
    return e(str(value or 'Unknown')[:10])

def featured_deals(offers):
    if not offers:
        return '<p class="empty">No verified discounts currently. Browse published rates below.</p>'
    # One offer per provider, ordered by the actual introductory monthly price.
    chosen, seen = [], set()
    for offer in sorted(offers, key=lambda x: Decimal(x['promo_monthly_usd'])):
        if offer['provider'] in seen:
            continue
        seen.add(offer['provider'])
        chosen.append(offer)
        if len(chosen) == 3:
            break
    result = []
    for x in chosen:
        renewal = (money(x['renewal_monthly_usd'], 'USD') + '/mo'
                   if x.get('renewal_monthly_usd') else 'Check renewal')
        upfront = (money(x['upfront_usd'], 'USD') + ' upfront'
                   if x.get('upfront_usd') else 'Check upfront total')
        result.append(
            f'<article class="offer-card"><div class="offer-top"><strong>{e(x["provider"])}</strong>'
            f'<span class="saving">Save {e(x["discount_percent"])}%</span></div>'
            f'<h3>{e(x["plan"])}</h3><div class="big-price">{money(x["promo_monthly_usd"], "USD")}'
            f'<small>/mo intro</small></div><p class="offer-old"><del>{money(x["regular_monthly_usd"], "USD")}/mo</del>'
            f' · {e(x["promo_months"])} months</p>'
            f'<div class="spec-strip"><span>{e(x["vcpus"])}</span><span>{e(x["memory"])}</span>'
            f'<span>{e(x["disk"])}</span></div><p class="offer-terms">{e(x["contract_note"])}<br>'
            f'Renewal: {renewal} · {upfront}</p><p class="checked">Source checked {checked(x["verified_at"])}</p>'
            f'<a class="primary-link" href="/{route_for(x)}">View deal &amp; conditions <span aria-hidden="true">→</span></a></article>')
    return '<div class="offer-grid">' + ''.join(result) + '</div>'

def catalog(data, pricing_cards, offers):
    """Do not invent stock, convert currencies or promote list rows to discounts."""
    rows, providers = [], []
    for provider in data.get('providers', []):
        name = provider['name']
        if name not in pricing_cards:
            continue
        plans = rows_of(provider)
        if not plans:
            continue
        currency = plans[0]['currency']
        route = '/' + slug(name) + '-pricing/'
        first = plans[0]
        providers.append((currency, Decimal(first['monthly_usd']), name,
            f'<a class="provider-tile" href="{e(route)}"><strong>{e(name)}</strong>'
            f'<span class="provider-price">{money(first["monthly_usd"], currency)} <small>/mo listed</small></span>'
            f'<span>{e(currency)} · {len(plans)} plans · {checked(first["checked_at"])}</span>'
            f'<span class="provider-cta">See pricing &amp; billing →</span></a>'))
        for plan in plans:
            rows.append((currency, Decimal(plan['monthly_usd']), name, plan['model'], plan, route))
    rows.sort(key=lambda x: (x[0] != 'USD', x[0], x[1], x[2], x[3]))
    providers.sort(key=lambda x: (x[0] != 'USD', x[0], x[1], x[2]))
    rendered = []
    for currency, price, name, model, p, route in rows:
        # Every published quote retains its own billing caveat, including
        # introductory rates, monthly caps, IPv6-only and location restrictions.
        note = p['price_note']
        evidence = ('Owner-copied official table' if p.get('evidence_kind') == 'owner_manual_firstparty'
                    else 'First-party source check')
        rendered.append(
            f'<tr data-plan data-currency="{e(currency)}" data-price="{price}" '
            f'data-search="{e(" ".join([name, model, p["cpu"], p["memory"], p["storage"], note]))}">'
            f'<td><a class="plan-name" href="{e(route)}">{e(name)}</a><small>{e(model)}</small></td>'
            f'<td><strong class="row-price">{money(p["monthly_usd"], currency)}</strong><small>{e(currency)} / mo listed</small></td>'
            f'<td>{e(p["cpu"])}<small>{e(p["memory"])}</small></td>'
            f'<td>{e(p["storage"])}<small>{e(p.get("transfer") or "See source")}</small></td>'
            f'<td><small>{e(note)}</small><small class="checked">Source checked {checked(p["checked_at"])} · {e(evidence)}</small></td>'
            f'<td><a class="detail-link" href="{e(route)}">Details →</a></td></tr>')
    usd_budget_rows = [x for x in rows if x[0] == 'USD' and x[1] < Decimal('5')]
    # This is a count of published rates, not checkout quotes or stock.
    budget_answer = (
        f'{len(usd_budget_rows)} published USD plans from '
        f'{len({x[2] for x in usd_budget_rows})} providers currently list a monthly rate under $5.'
        if usd_budget_rows else 'No currently published USD plan lists a monthly rate under $5.'
    )
    return dict(
        budget_answer=e(budget_answer),
        plan_count=len(rows), provider_count=len({x[2] for x in providers} | {x['provider'] for x in offers}), deal_count=len(offers),
        snapshot=checked(max([p['checked_at'] for _,_,_,_,p,_ in rows] + [x['verified_at'] for x in offers] + ['Unknown' if not (rows or offers) else ''])),
        featured=featured_deals(offers),
        plan_rows=''.join(rendered),
        provider_tiles=''.join(x[3] for x in providers) + ''.join(
            f'<a class="provider-tile" href="/providers/{slug(name)}/"><strong>{e(name)}</strong>'
            f'<span>{sum(x["provider"] == name for x in offers)} verified discount records</span>'
            '<span class="provider-cta">View verified offers →</span></a>'
            for name in sorted({x['provider'] for x in offers} - {x[2] for x in providers})),
    )
