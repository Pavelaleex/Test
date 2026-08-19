# PawPrints — Facebook (Meta) Ads Launch Plan

Prepared August 2026. Scope: **Meta ads only** (Facebook + Instagram run from the same
Ads Manager — you set up once and get both). Written for a first-time advertiser:
every phase has a short **Why** (so decisions make sense) and a **Do this** checklist
(the exact actions to take).

---

## The strategy in one paragraph

In 2026, Facebook ads for a small store are **not** won with clever audience
targeting — Meta's system finds buyers on its own and mostly ignores manual targeting.
Your job is four things: **(1)** give Meta correct purchase data (the Pixel +
Conversions API), **(2)** feed it strong images and videos — *the creative is the
targeting now*, **(3)** hold a steady budget long enough for the system to learn, and
**(4)** judge results with one simple number: break-even cost per purchase. Everything
below just operationalizes those four things.

**PawPrints' advantage:** hand-drawn dog portraits are inherently thumb-stopping, and
dog owners are one of the most responsive audiences on Meta. The product *is* the ad.

---

## Phase 0 — Store readiness (blockers — no money spent until these are done)

**Why:** Every ad click costs real money. Sending paid clicks to a password-protected
store, placeholder products, or a broken checkout burns the budget and also poisons
the data Meta learns from. Meta will additionally disapprove ads that lead to a
password page.

**Do this:**

- [ ] Real product cards live — actual tee mockups/photos from Alexey, not the striped
      placeholders. Minimum **6–10 products** published to the Online Store channel.
- [ ] Remove the storefront password (Shopify admin: Online Store → Preferences).
- [ ] Rename the store from "My Store" (Settings → General) — the name appears in
      checkout, order emails, and receipts, and "My Store" destroys trust at the
      exact moment someone enters a card number.
- [ ] Shipping rates configured; **Refund, Privacy, Terms, and Shipping policies**
      published (Settings → Policies). Meta reviews these; so do customers.
- [ ] Place one real test order end-to-end (buy, pay, refund) to confirm checkout works.
- [ ] Decide the **one launch country** (see Budget section) — where can you ship
      reliably and affordably? All examples below use USD; substitute your currency.

---

## Phase 1 — Accounts & tracking (≈ 2–3 hours, one-time)

**Why:** The Pixel + Conversions API is how Meta *sees* who visited, added to cart,
and bought. Without it Meta optimizes blind and every dollar works several times
worse. The Conversions API (server-side tracking through Shopify) matters because
iPhone privacy settings block a large share of browser-only pixel data. The product
catalog sync is what later enables ads that automatically show people the exact tees
they looked at.

**Do this — in order:**

1. [ ] Create a **Meta Business Portfolio** at business.facebook.com (this is the
       container that owns everything else). Turn on **two-factor authentication** —
       hijacked ad accounts are the most common small-advertiser disaster.
2. [ ] Create the **PawPrints Facebook Page**: logo as profile picture, a cover image,
       and 3–5 real posts (product shots, a sketch in progress). People click through
       to the page from ads; an empty page kills trust.
3. [ ] Create/connect a **PawPrints Instagram account**, linked to the Page. Seed
       6–9 posts (the portrait art makes this easy).
4. [ ] In Business Settings, create the **Ad Account**. Set currency and timezone
       carefully — **they cannot be changed later**. Add a payment method.
5. [ ] In Shopify admin, install the official **Facebook & Instagram app** (by Meta)
       and connect it to the Business Portfolio. This automatically installs the
       Pixel **and** the Conversions API **and** syncs the product catalog — no code.
6. [ ] Verify tracking in **Meta Events Manager → Test events**: browse the store,
       add to cart, reach checkout — confirm `PageView`, `ViewContent`, `AddToCart`,
       `InitiateCheckout` fire. Confirm `Purchase` with your Phase 0 test order.

New ad accounts start with an automatic spending limit that rises as you spend and
pay successfully — this is normal, not a problem, at a $25/day budget.

---

## Phase 2 — Creative production (the real lever)

**Why:** With targeting automated, the ad creative decides who Meta shows the ad to —
a Dachshund video finds Dachshund owners *by itself*, because Meta watches who stops
scrolling. Meta's own guidance is to supply many diverse creatives so the system can
match different ads to different people. Volume of *angles* beats production polish:
phone-shot, native-feeling content routinely outperforms studio work.

**Produce before launch (10–12 assets, all phone + CapCut is fine):**

| # | Asset | Format | Notes |
|---|-------|--------|-------|
| 1–2 | **Sketch time-lapse**: dog portrait being hand-drawn, ends on the finished tee | Video 15–30s, vertical 9:16 + square 1:1 | The #1 asset. Process content is the strongest hook this brand has. |
| 3–4 | Tee worn by a person **standing next to the matching dog** | Static + short video | "Dog matches shirt" is the money shot for this niche. |
| 5–6 | Clean product statics: tee flat-lay / on-model, one per hero breed | Static 1:1 + 4:5 | From Alexey's product photography. |
| 7 | **Breed carousel**: one card per breed design | Carousel, 5–8 cards | People swipe hunting for their breed — high engagement. |
| 8 | Unboxing / first-reaction, UGC style | Video 15–30s | Ask the first friendly customers; imperfect is good. |
| 9 | Gift angle: portrait tee as a gift for a dog person | Static or video | Becomes the Q4 hero (see Phase 5). |
| 10 | Custom-portrait teaser: "your dog, hand-drawn" | Video or static | Higher-priced commission angle; secondary at launch. |

**Hooks (first line / first 3 seconds decide everything). Write 3–5 per asset, e.g.:**

- "POV: someone hand-drew your dog"
- "Dachshund people will understand."
- "Stop scrolling if you have a golden retriever"
- "The only t-shirt your dog approves of"
- "If your dog were a t-shirt…"

**Rules:** brand/product visible in the first 3 seconds; design for sound-off
(captions on); no more than ~20% text on statics; every ad links to the **specific
product or breed collection**, never the homepage.

---

## Phase 3 — Launch campaign (click-by-click)

**Why this structure:** Simple beats clever. In 2026, one consolidated
Advantage+ sales campaign with a handful of diverse ads outperforms the old
many-ad-sets structures, because splitting a small budget across ad sets starves
the learning system. One campaign, one budget, 4–6 ads. That's the whole account.

**Do this in Ads Manager:**

1. [ ] Create → Objective: **Sales**.
2. [ ] Keep the **Advantage+ (automated) setup** — this is the recommended default.
3. [ ] Conversion location: **Website**. Performance goal: **maximize conversions**.
       Conversion event: **Purchase** — *never* Add to Cart or Link Clicks. Meta
       delivers exactly what you ask for: ask for clickers, get cheap clicks that
       never buy; ask for purchasers, get buyers.
4. [ ] Budget: **$25/day**, no end date. Attribution: default (7-day click, 1-day view).
5. [ ] Audience: your launch country only, age 18–65+, **no interests, no lookalikes,
       no detailed targeting**. Broad is correct — the creative does the targeting.
       Existing-customer budget cap: 0–10% (you have no existing customers yet).
6. [ ] Placements: **Advantage+ placements** (all). Don't hand-pick.
7. [ ] Ads: upload **4–6 ads** — 2 videos (time-lapse + dog-matches-shirt), 2 statics,
       1 breed carousel, optionally 1 catalog ad. Leave Advantage+ creative
       enhancements on, but preview each: **turn off any enhancement that alters the
       portrait artwork** (some auto-filters mangle illustration).
8. [ ] Publish. Then **do not touch anything for 72 hours** (every edit restarts
       the learning phase).

**Do NOT (each of these is the classic beginner money-burner):**

- Don't use the **Boost post** button — it optimizes for engagement, not sales.
- Don't run Traffic/Engagement/Awareness objectives "to warm up" — myth; costs money, buys nothing.
- Don't create many $3–5 ad sets per interest — starves learning.
- Don't edit or add budget daily — resets learning every time.
- Don't judge anything in the first 72 hours.

---

## Phase 4 — Reading results & decision rules (Weeks 1–4)

**Why:** One number governs everything — **break-even cost per purchase** (how much
you can pay Meta for one order before losing money). Every other metric only explains
*why* that number is good or bad.

**Worked example — replace with real numbers before launch:**

| Line | Example |
|------|---------|
| Tee price | $34.99 |
| Blank + printing + packaging + shipping | −$16.00 |
| Payment fees (~3%) | −$1.05 |
| **Margin before ads = break-even cost per purchase** | **≈ $18** |
| Break-even ROAS (price ÷ margin) | ≈ 2.0 |

Early target: cost per purchase **at or under ~$18**; under $15 is genuinely good.
Slightly above break-even in month 1 is acceptable — you're buying data, reviews,
and an email list, not just orders.

**Check twice a week, 15 minutes, in this order (Ads Manager columns:
Amount spent · CPM · CTR (link) · Adds to cart · Purchases · Cost per purchase):**

| Signal | Meaning | Action |
|--------|---------|--------|
| Ad spent ~3× break-even CPA (≈ $50) — zero purchases, zero add-to-carts | Ad or offer isn't landing | Turn that ad off |
| CTR (link) < 0.7% after ~1,500 impressions | Creative is weak | Replace the hook / first 3 seconds |
| CTR ≥ 1.5% but no add-to-carts | Ad is fine; product page isn't | Fix page: price clarity, photos, sizing, reviews |
| Add-to-carts but no purchases | Checkout friction | Usually shipping-cost shock — show shipping earlier |
| Cost per purchase ≤ break-even for 7 days | A winner | Scale it (Phase 5) |

Healthy 2026 benchmarks for apparel: CTR (link) ≈ 1–1.5%+, CPM ≈ $10–25 (US),
site conversion rate ≈ 2–3%.

**About "Learning limited":** Meta wants ~50 purchases/week to fully optimize; at
$25/day you won't reach that, so the campaign may sit in "Learning limited"
**permanently. This is normal at small budgets** — ads still work, just less
efficiently. Do not restructure the account to chase this label away.

**Weekly rhythm:** add 1–2 new ad variations per week *inside the same campaign*
(new hooks on winning ads first — never new campaigns), and kill losers by the
rules above. Change one thing at a time.

---

## Phase 5 — Scaling & Q4 (Month 2+)

**Why:** Budget raises above ~20% at once reset the learning phase and spike costs;
retargeting needs a minimum pool of visitors before it can work. And PawPrints is a
**gift product** — Q4 (November–December) is when pet-portrait brands make a
disproportionate share of the year, so the whole autumn is preparation for it.

**Do this:**

- [ ] Scale winners **+20% every 3–4 days** while cost per purchase stays at or
      under break-even; watch 48h after each raise. Revert if CPA jumps.
- [ ] Once the store has ~1,500+ visitors/30 days, add a **catalog retargeting
      campaign at $5–10/day** (Advantage+ catalog ads: automatically shows people
      the exact tees they viewed).
- [ ] Keep creative fresh: 2–3 new variations weekly; retire ads when frequency
      passes ~3–4 and results decay.
- [ ] Capture emails from day one (Shopify email signup + a small first-order
      discount) — every future launch and Q4 promo becomes cheaper.
- [ ] **Q4 plan:** early Nov, shift the gift-angle and custom-portrait creatives to
      the front and raise budget on winners; publish a "order by ~Dec 10 for
      Christmas delivery" deadline in ads and site banner (deadline pressure is the
      strongest Q4 hook for made-to-order products).

---

## Budget & timeline summary

| When (2026) | Focus | Ad spend |
|------|-------|----------|
| Now → early Sept | Phase 0–2: store ready, tracking verified, 10–12 creatives made | $0 |
| September | Phase 3–4: launch 1 campaign, learn, iterate weekly | $25/day ≈ $750/mo |
| October | Find 2–3 winning ads; start scaling; add retargeting if traffic allows | $25–40/day |
| Nov–Dec | Q4 gift push: scale winners, gift + custom-portrait angles, delivery deadline | $40–75/day if profitable |

Floor to even start: **$20/day**. Below that, purchase data trickles in too slowly for
the system (or you) to learn anything. If cash is tight, launch later rather than
thinner.

---

## Glossary (the terms Ads Manager will throw at you)

- **Pixel / Conversions API (CAPI):** browser + server tracking that reports store
  events (views, carts, purchases) to Meta. The Shopify app installs both.
- **Catalog:** your synced product feed; powers ads that auto-show specific products.
- **Advantage+ / ASC:** Meta's automated campaign type — it picks audience,
  placement, and ad combinations itself.
- **CPM:** cost per 1,000 ad impressions. **CPC:** cost per click.
- **CTR (link):** % of viewers who click the link. Main creative-quality signal.
- **AOV:** average order value. **CPA / cost per purchase:** ad cost of one order.
- **ROAS:** revenue ÷ ad spend (2.0 = $2 back per $1 spent).
- **Learning phase:** the period after launch/edits when Meta experiments; results
  are volatile and every edit restarts it.
- **Frequency:** average times one person saw the ad; high frequency + decaying
  results = creative fatigue.
- **Attribution (7-day click / 1-day view):** which orders Meta credits to the ad.

---

*Assumptions to confirm before launch: launch country, real price/COGS for the
break-even math, and Alexey's product photography timeline. The $34.99 example
economics are placeholders.*
