---
name: affiliate-tracker-ops
description: Use when conversions are not attributing, a postback is not firing or is firing twice, a click id stops being forwarded somewhere between the ad and the offer, tracker and platform and network report three different numbers, or a tracking domain, redirect chain or traffic-source macro needs to be set up or debugged. Covers Zeustrack, Voluum, Binom, Keitaro and any tracker built on the same click-id and postback model.
---

# Affiliate Tracker Ops

## Overview

A conversion that does not show up is almost never a tracker bug. It is a broken
parameter chain: a macro that was never replaced, a click id that stopped being
forwarded at one hop, or a postback template pointing at the wrong token.

**Core principle: the click id is the only thing tying money to traffic. Follow it,
hop by hop, before touching anything else.**

```
traffic source -> tracking domain -> lander -> offer -> conversion -> postback -> stats
```

Every failure in this stack happens at one of those arrows, and the tools below tell
you which one.

## When to use

- Conversions are missing, duplicated, or arriving with zero payout
- A campaign that worked yesterday stopped today
- Tracker, ad platform and affiliate network report three different numbers
- Setting up a new traffic source, offer, network template or tracking domain
- Building a postback URL, or debugging one that fires and attributes to nothing
- Sending conversions back to Meta CAPI, TikTok Events API or Google offline conversions

**Not in scope, deliberately:** serving different content to ad reviewers than to users.
Page-swapping to get past ad review violates every major platform's policy, it is not a
tracking problem, and nothing here helps with it. Filtering here means bot and
click-fraud filtering, which is a different thing with a different purpose.

For the money side of the same work (profit per country, payout reconciliation,
break-even CPL, account triage), use `cpa-profit-ops`.

## Diagnose in three commands

```bash
# 1. Is any single URL malformed?
python3 scripts/track.py inspect "https://t.example/click?clickid=__CID__&s1="

# 2. Where does the click id die?
python3 scripts/track.py chain \
  "ad=https://t.example/click?clickid=abc123" \
  "lp=https://lander.example/?clickid=abc123" \
  "offer=https://offer.example/?aff_sub=abc123" \
  --param clickid

# 3. Is the postback template valid?
python3 scripts/track.py postback "https://t.example/postback?clickid={clickid}&payout={payout}"
```

`chain` follows the **value**, not the key name, so it keeps working when the parameter
is renamed from `clickid` to `sub1` to `aff_sub` along the way. That renaming is normal
and is exactly why chains are hard to debug by eye.

## What breaks, in order of frequency

| Symptom | First thing to check |
|---|---|
| Clicks, no conversions | Click id reaching the offer: `chain` |
| Conversions with zero revenue | Payout token missing from the postback template |
| More conversions than leads | Duplicate postbacks enabled on a funnel-state integration |
| Fewer conversions than leads | Duplicates disabled on a lead / deposit / FTD integration |
| Worked yesterday, dead today | Account state, then offer state, then certificate, in that order |
| Parameters vanish after redirect | A 301 to a canonical URL rebuilding the URL without the query |
| Works on desktop, not on mobile | Certificate missing an intermediate |

Full decision trees: `references/troubleshooting.md`.

## Duplicate postbacks: the setting everyone gets wrong

| Integration | Duplicates | Why |
|---|---|---|
| Lead, then deposit, then FTD on one click | **enabled** | Three real conversions on one click id. Disabled, the tracker keeps the first and silently drops the rest. |
| Funnel states: pending, approve, reject | **disabled** | State changes on one conversion. Enabled, one lead becomes three and revenue triples. |

Separate them with `type=lead` / `type=deposit` / `type=ftd` versus
`type=funnel&state=approve`. **Only positive states count as revenue**: pending is a
notification, and rejected must subtract.

## Macros lie, so verify them

`__AID__` on TikTok is the ad **group** id, not the ad. `__CID__` is the **creative**,
not the campaign. `{campaign_item_id}` on Taboola is the creative. The platform's own
click id (`fbclid`, `ttclid`, `gclid`, `msclkid`) is appended automatically and must
never be added by hand, but must be captured at the first hop and stored, because
server-side conversion feedback needs it later.

```bash
python3 scripts/track.py macros --source tiktok
```

Tables copied from each platform's documentation, with links, in
`references/traffic-source-macros.md`.

## Reconciliation

Tracker, platform and network never match, and that is correct: they count different
things at different times in different timezones. The gap that decides whether you made
money is **delivered leads versus paid leads**, which no platform dashboard can see.
Normal gap sizes, the timezone rules, and the weekly procedure are in
`references/kpi-reconciliation.md`.

## Common mistakes

- **Changing a setting before reproducing the failure.** Generate one real click, follow
  it through every hop, fire the postback manually with that exact id. A fix applied to
  an unconfirmed cause leaves you with two problems.
- **Trusting the network's test environment.** It is a simulator, not a validator: it
  replays the response you asked for and does not check your targeting or offer mapping.
- **Copying a postback template between networks.** Token names are network-specific.
  The URL will look right and attribute nothing.
- **Reading only the final URL.** The parameter usually dies in an intermediate redirect
  that the browser bar never shows you.
- **Testing from your own country on desktop with a warm cache.** Test from the target
  geo, on mobile, cold.
