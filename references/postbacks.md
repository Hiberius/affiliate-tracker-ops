# Postbacks and server-to-server conversion tracking

## What a postback actually is

The network fires an HTTP request to your tracker when a conversion happens, carrying
the click id it received from you at click time. The tracker looks up that click id,
finds the visit, and attributes the conversion.

```
click:      you  -> network:   ...?aff_click_id={your_click_id}
conversion: network -> you:    https://your.tracker/postback?clickid=<that same id>&payout=<amount>
```

Everything that breaks in conversion tracking breaks in one of those two lines.

## The template

```
https://<tracking-domain>/postback?clickid={network_click_id_token}&payout={network_payout_token}&type=lead
```

Non-negotiable properties:

| Requirement | Why |
|---|---|
| HTTPS | Some networks refuse to fire on plain HTTP and report nothing back to you |
| A click id **token**, not a value | A fixed value attributes every conversion to one click |
| A payout token | Without it conversions register at zero revenue and every ROI reads -100% |
| Tokens in the **network's** syntax | `{clickid}` is your tracker's. The network substitutes its own token names. Copy them from the network's documentation, never from another network's template. |

`track.py postback "<url>"` checks all four.

## Duplicate postbacks: the setting people get wrong

| Scenario | Duplicates | Why |
|---|---|---|
| Lead, then deposit, then FTD on the same click | **enabled** | Three separate conversions on one click id. With duplicates off, the tracker records the first and silently discards the rest, and your deposit numbers stay at zero forever. |
| Funnel states: pending, approved, rejected | **disabled** | These are state changes on one conversion, not new conversions. With duplicates on, one lead becomes three and revenue triples. |

Distinguish them with a `type` parameter: `type=lead`, `type=deposit`, `type=ftd` for
the first case; `type=funnel&state=approve` for the second.

**Only positive states count as revenue.** A pending postback is a notification, not
money. Rejected leads must reduce, not increase, the revenue figure. If your tracker
counts pending as revenue, every dashboard overstates profit until the network settles.

## Click id integrity

The click id must survive every hop between the ad and the offer. It usually dies in
one of four places:

1. **The ad URL macro was never replaced.** The value arrives as the literal `__CID__`
   or `{campaign_id}`. Every click sends the same string, so every conversion attributes
   to whichever click was first.
2. **The lander drops it.** A static link on an external lander does not forward the
   parameter. External landers need the tracker's dynamic click script, or hardcoded
   `?clickid={clickid}` pass-through.
3. **A redirect strips the query string.** A 301 to a canonical URL, a trailing-slash
   redirect, or an http to https upgrade at the CDN. Check the whole chain, not the
   final URL.
4. **The offer page does not accept the parameter name.** The network expects `aff_sub`
   and you are sending `sub1`.

`track.py chain ad=<url> lp=<url> offer=<url> --param clickid` finds which of the four
it is by following the value, not the key name, across the hops.

## Sending conversions back to the ad platform

Server-to-server conversion feedback (Meta CAPI, TikTok Events API, Google offline
conversions) needs three things the click id alone does not provide:

- **The platform's own click id**: `fbclid`, `ttclid`, `gclid`, `msclkid`. These are
  appended by the platform at click time. Capture and store them at the first hop, or
  they are gone.
- **An event id shared with the browser pixel**, so the platform can deduplicate the
  browser event and the server event into one. Without it, one conversion counts twice
  and the platform optimises against inflated data.
- **An event time inside the platform's acceptance window**, usually seven days. A
  batch replay of older conversions is silently dropped.

Send only conversions you would be willing to be optimised against. Feeding back
rejected or unpaid leads teaches the platform to find more of them.

## Testing a postback before it matters

1. Generate a real click through the full chain and note the click id.
2. Fire the postback manually with `curl` using that id.
3. Confirm the conversion appears on the right campaign, with the right payout, in the
   right currency.
4. Fire it a second time and confirm the duplicate behaviour matches what you configured.
5. Only then ask the network to switch to production.

A network's test environment is usually a **simulator, not a validator**: it replays the
response you asked it for and does not check whether your targeting, department or offer
mapping is correct. Passing the test environment proves the format is right and nothing
else.
