# Troubleshooting

Ordered by how often each one is the real cause. Work down the list; do not start in
the middle because a symptom looks specific.

## Clicks arrive, conversions do not

1. **Is the click id reaching the offer?** `track.py chain` across ad, lander and offer.
   If it dies before the offer, nothing downstream can work.
2. **Is the postback firing at all?** Ask the network for their delivery log, or check
   your tracker's raw postback log. A postback that never fires and a postback that
   fires against an unknown click id look identical on your dashboard.
3. **Does the click id in the postback match the format you sent?** URL-encoded on one
   side and raw on the other is the classic mismatch.
4. **Is the tracker's attribution window shorter than the network's conversion lag?**
   A network that reports leads 26 hours later against a 24-hour window loses all of them.

## Conversions arrive with zero payout

The payout token is missing or wrong in the postback template, or the network sends the
payout in a parameter your tracker is not reading. Fix the template, then ask the
network to replay the affected conversions; most will.

## Conversion count is higher than the number of leads

Duplicate postbacks are enabled on a funnel-state integration. Each state change is
being counted as a new conversion. Disable duplicates for funnel-type postbacks.

## Conversion count is lower than the number of leads

The mirror image: duplicates are disabled on an integration that legitimately fires
lead, deposit and FTD on the same click id. Enable duplicates and separate the events
with a `type` parameter.

## Tracker, platform and network all report different numbers

They always do. See `kpi-reconciliation.md`; the question is whether the gap is inside
the normal band or not.

## Everything worked yesterday and stopped today

In this order:

- Ad account state: disabled, spend cap reached, payment method failed
- Offer state: capped, paused by the network, geo removed
- Domain: certificate expired, DNS changed, registrar suspension
- Landing page: host down, or a deploy that dropped the tracking script
- The platform changed a macro or deprecated one

The first two account for most cases and take a minute to check.

## Tracking domain problems

| Symptom | Cause |
|---|---|
| Redirect works on desktop, not on mobile | Certificate missing an intermediate, which mobile browsers enforce more strictly |
| Parameters disappear after the redirect | A 301 to a canonical URL is rebuilding the URL without the query string |
| Some countries fail | DNS not fully propagated, or the domain is on a local blocklist |
| Intermittent 5xx under load | The redirect server is undersized, and every failed redirect is a paid click you lost |

Always test the full chain from the target country, on mobile, on a cold cache.

## The rule

**Reproduce before changing anything.** Generate one real click, follow it through every
hop, fire the postback manually with that exact click id. A fix applied to a cause you
did not confirm creates a second problem on top of the first one, and now you have two.
