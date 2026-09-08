# Traffic source macros

Macro syntax differs per platform and the abbreviations lie. Everything below is
copied from the platform's own documentation, linked under each table. Verify against
the current docs before a launch: platforms deprecate macros without notice.

`track.py macros --source <name>` prints the same tables at the terminal.

## GOOGLE

Syntax: `{macro} (ValueTrack)`

| Macro | Contains |
|---|---|
| `{campaignid}` | campaign id |
| `{adgroupid}` | ad group id |
| `{creative}` | ad id |
| `{keyword}` | keyword |
| `{matchtype}` | e / p / b |
| `{network}` | g / s / d |
| `{device}` | m / t / c |
| `{loc_physical_ms}` | location id |

**Note.** gclid is appended by the platform. Use the final URL suffix, not the tracking template, unless you know why you want the template.

Docs: https://support.google.com/google-ads/answer/6305348

## META

Syntax: `{{macro}}`

| Macro | Contains |
|---|---|
| `{{campaign.id}}` | campaign id |
| `{{campaign.name}}` | campaign name |
| `{{adset.id}}` | ad set id |
| `{{adset.name}}` | ad set name |
| `{{ad.id}}` | ad id |
| `{{ad.name}}` | ad name |
| `{{placement}}` | placement |
| `{{site_source_name}}` | fb / ig / an / msg |

**Note.** fbclid is appended by the platform, never add it yourself.

Docs: https://www.facebook.com/business/help/2360940870872492

## MICROSOFT

Syntax: `{Macro}`

| Macro | Contains |
|---|---|
| `{CampaignId}` | campaign id |
| `{AdGroupId}` | ad group id |
| `{AdId}` | ad id |
| `{MatchType}` | match type |
| `{Device}` | device |

**Note.** msclkid is appended by the platform when auto-tagging is on.

Docs: https://help.ads.microsoft.com/apex/index/3/en/56799

## TABOOLA

Syntax: `{macro}`

| Macro | Contains |
|---|---|
| `{campaign_id}` | campaign id |
| `{campaign_name}` | campaign name |
| `{campaign_item_id}` | item / creative id |
| `{site}` | publisher site name |
| `{site_id}` | publisher site id |
| `{platform}` | Desktop / Mobile / Tablet |
| `{title}` | headline |
| `{thumbnail}` | image or video url |
| `{cpc}` | realtime CPC bid, encrypted |
| `{cachebuster}` | random per impression |

**Note.** The click id macro is issued per account; ask your account manager for it rather than guessing. {campaign_item_id} is the creative.

Docs: https://developers.taboola.com/pixel/docs/url-params-for-tracking

## TIKTOK

Syntax: `__MACRO__`

| Macro | Contains |
|---|---|
| `__CAMPAIGN_ID__` | campaign id |
| `__CAMPAIGN_NAME__` | campaign name |
| `__AID__` | ad GROUP id |
| `__AID_NAME__` | ad group name |
| `__CID__` | creative id |
| `__CID_NAME__` | creative name |
| `__ADID_V2__` | ad id, Smart+ campaigns only |
| `__PLACEMENT__` | placement |

**Note.** __AID__ is the ad GROUP id and __CID__ is the CREATIVE id. The ad id is __ADID_V2__ and it is empty on classic campaigns. ttclid is auto appended; adding it yourself creates duplicates.

Docs: https://ads.tiktok.com/help/article/tracking-url

## Rules that apply everywhere

- **Ids are stable, names are not.** Track on the id and keep the name for reading.
  A rename breaks every report keyed on the name.
- **The platform's own click id is appended automatically** (`fbclid`, `ttclid`,
  `gclid`, `msclkid`). Never add it to your template; capture it at the first hop and
  store it, because you need it later for server-side conversion feedback.
- **A macro that resolves to nothing produces an empty parameter, not a missing one.**
  Downstream systems see the key with an empty value, which is why `track.py inspect`
  reports empty parameters as a finding rather than ignoring them.
- **Test with a real click before spending.** Launch one ad, click it yourself, and
  read the parameters that actually arrived. Assumed macros are the most expensive
  kind of assumption in this stack.
