<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="assets/hero-dark.svg">
    <source media="(prefers-color-scheme: light)" srcset="assets/hero-light.svg">
    <img alt="Affiliate Tracker Ops: an Agent Skill for click id chains, S2S postbacks and traffic source macros in Zeustrack, Voluum, Binom and Keitaro" src="assets/hero-dark.svg" width="100%">
  </picture>
</p>

<h1 align="center">Affiliate Tracker Ops</h1>

<p align="center"><b>Find where the click id dies between ad, lander, offer and postback. Postback validation, verified traffic-source macros, and reconciliation across tracker, ad platform and affiliate network. Zeustrack, Voluum, Binom, Keitaro.</b></p>

<p align="center">
<a href="LICENSE"><img alt="License: MIT" src="https://img.shields.io/badge/License-MIT-2ea44f.svg"></a>
  <img alt="Python 3.8+" src="https://img.shields.io/badge/python-3.8%2B-3776AB?logo=python&logoColor=white">
  <img alt="Zero dependencies" src="https://img.shields.io/badge/dependencies-0-6E56CF">
  <img alt="No network calls" src="https://img.shields.io/badge/network-never-8f9bb8">
  <img alt="26 tests" src="https://img.shields.io/badge/tests-26%20passing-2ea44f">
</p>

<p align="center">
  <code>npx skills add Hiberius/affiliate-tracker-ops</code>
</p>

<p align="center">
  <sub>Works with Claude Code, Claude Desktop, Codex, Cursor, Windsurf, OpenClaw and
  anything else that reads a <code>SKILL.md</code>.</sub>
</p>

---


## The problem

A conversion that does not show up is almost never a tracker bug. It is a broken
parameter chain, and there are only four places it can break:

1. the ad URL macro was never replaced
2. the lander does not forward the parameter
3. a redirect strips the query string
4. the offer expects a different parameter name

Every hour spent guessing between those four is an hour not spent buying traffic.

## What it does

| Command | What you get |
|---|---|
| `inspect` | Unreplaced macros, duplicate keys, empty values, unencoded nested URLs, double encoding, missing click id, http, parameters after `#` |
| `chain` | Where the click id dies across ad, lander, offer and postback |
| `postback` | Validates a postback template: click id token, payout token, https, hardcoded values |
| `macros` | Verified macro tables for Meta, TikTok, Google, Taboola and Microsoft, with links to each platform's own documentation |


## How it works inside

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="assets/diagram-dark.svg">
    <source media="(prefers-color-scheme: light)" srcset="assets/diagram-light.svg">
    <img alt="How Affiliate Tracker Ops works: the click id followed by value across ad, tracking domain, lander, offer, network and postback" src="assets/diagram-dark.svg" width="100%">
  </picture>
</p>


## Find the break

```bash
python3 scripts/track.py chain \
  ad=https://t.example/click?clickid=abc123 \
  lp=https://lander.example/?x=1 \
  offer=https://offer.example/?aff_sub=abc123 \
  --param clickid
```

```
ad           clickid        ok        abc123
lp           -              missing
offer        s1             ok        abc123

The chain breaks at 'lp' (missing). It was still intact at 'ad', so the problem is in
what 'ad' passes on, not upstream of it.
```

It follows the **value**, not the key name, so it keeps working while the parameter is
renamed from `clickid` to `sub1` to `aff_sub` along the way. That renaming is normal and
is exactly what makes these chains hard to read by eye.

## One malformed URL, explained

```bash
python3 scripts/track.py inspect "http://t.example/c?cid=__CID__&sub1=&sub1=x"
```

```
WARNING   http, not https: browsers and networks will drop or downgrade parameters on redirect
CRITICAL  duplicate parameter 'sub1': the receiver keeps one of them and you cannot predict which
CRITICAL  cid still contains the literal macro __CID__ (TikTok style __MACRO__): it was never
          replaced, so every click sends the same value
WARNING   sub1 is empty: the macro produced nothing or the source never filled it
```

## The macros lie

`__AID__` on TikTok is the ad **group** id, not the ad. `__CID__` is the **creative**, not
the campaign. `{campaign_item_id}` on Taboola is the creative. Getting this wrong produces
a report that looks correct and groups everything at the wrong level.

## Not in scope

Serving different content to ad reviewers than to users. That violates every major
platform's policy, it is not a tracking problem, and nothing here helps with it. Filtering
in this skill means bot and click-fraud filtering.


## Documentation

- [`SKILL.md`](SKILL.md) — the skill itself, what the agent reads
- [`references/postbacks.md`](references/postbacks.md) — postback anatomy, the duplicate rule, click id integrity, server-side conversion feedback
- [`references/troubleshooting.md`](references/troubleshooting.md) — decision trees ordered by how often each cause is the real one
- [`references/traffic-source-macros.md`](references/traffic-source-macros.md) — verified macro tables for Meta, TikTok, Google, Taboola and Microsoft, with source links
- [`references/kpi-reconciliation.md`](references/kpi-reconciliation.md) — why tracker, platform and network never match, and which gaps are normal


## Related skills

- **[cpa-profit-ops](https://github.com/Hiberius/cpa-profit-ops)** — the money side of the same work
- **[lead-delivery-reconciliation](https://github.com/Hiberius/lead-delivery-reconciliation)** — what happens to the lead after the offer page
- **[competitor-ad-intelligence](https://github.com/Hiberius/competitor-ad-intelligence)** — what to put in the campaign this chain serves

All ten in one install:

```
/plugin marketplace add Hiberius/hiberius-skills
```


## Work with me

I build the systems these skills came out of: performance marketing infrastructure,
lead pipelines, ad account tooling, internal automation, and products on the Cloudflare
edge stack. If you need something like this built properly, I take on freelance and
contract work.

**[Christian Calabro — github.com/Hiberius](https://github.com/Hiberius)**

Performance marketing · media buying · TypeScript · Cloudflare Workers · Next.js · Python

---

## Contributing

Issues and pull requests welcome. The rule for a change to the skill itself: it has to
be something you learned by getting it wrong once, not something you read in the docs.

## License

MIT. No network calls, no telemetry, no dependencies.
