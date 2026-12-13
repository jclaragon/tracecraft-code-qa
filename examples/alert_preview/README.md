# Preview an Insights alert for Raven

A warehouse alert has three parts. The first names the problem. The next two say where stock is running low. Sending just the headline leaves the warehouse team without the locations.

**For the Raven v3.2.0 tag, keep both locations in the body.** Use blank lines between them. The incoming webhook reads `content`. The release doesn't unpack a separate list of replies.

## Try the example offline

Run these commands in this directory with Python 3.9 or later. The preview takes rendered Markdown on standard input. It doesn't accept a destination or send any messages.

```sh
python3 preview.py < example.md
python3 preview.py --threads < example.md
python3 -m unittest -v test_preview
```

| Target | Main post | Replies |
| --- | --- | --- |
| Single message | **Stock below reorder point** · Puebla · 3 units · León · 2 units | None |
| Thread-capable receiver | **Stock below reorder point** | Puebla · 3 units and León · 2 units |

The single-message preview joins all sections as paragraphs. The optional thread view places the first section in the main post. It limits the preview to 20 replies, following the development snapshot. The preview also normalizes Windows line endings and rejects an empty message. These are local display choices. It doesn't render templates or inspect query results.

## What I tested

I compared Insights v3.52.1 with two Raven revisions using a synthetic alert and isolated functions from the published source. [The six results](replay.json) include a control with an intentionally wrong reply count. The bundled preview has eight independent unit tests. [Source revisions](sources.json) identify the versions used for the offline comparison.

| Receiver and input | Parts parsed | Insights result in the replay |
| --- | ---: | --- |
| Raven v3.2.0, plain text | 1 of 1 | Passed |
| Raven v3.2.0, headline and two replies | 1 of 3 | Reply confirmation missing |
| Raven v3.2.0, three paragraphs in one post | 3 of 3 in one body | Passed |
| Raven development snapshot, plain text | 1 of 1 | Passed |
| Raven development snapshot, headline and two replies | 3 of 3 | Passed |
| Control, acknowledge one of two replies | 3 of 3 | Reply count mismatch |

The replay ran the Insights splitter, formatter, payload builder and confirmation check, and the Raven content and reply parsers where present. It substituted an in-memory receiver, simulated its response, fixed the clock and left Markdown as text. The preview and result file can be viewed without either app. Live delivery, database writes, notification behavior and rendering remain untested.

### Check the source

- [Insights v3.52.1](https://github.com/frappe/insights/blob/bae35a929378a6ea4da41c010c2bf7133c503a06/insights/insights/doctype/insights_alert/insights_alert.py#L278-L298) separates the first post from the remaining parts. [The sender checks the count](https://github.com/frappe/insights/blob/bae35a929378a6ea4da41c010c2bf7133c503a06/insights/insights/doctype/insights_alert/insights_alert.py#L516-L533).
- [Raven v3.2.0](https://github.com/frappe/raven/blob/5a5e4c48e477831d82943ba241e20cc9fb6ce578/raven/raven_integrations/doctype/raven_incoming_webhook/raven_incoming_webhook.py#L60-L87) processes one body and responds with plain text.
- [Raven development snapshot](https://github.com/frappe/raven/blob/7a727dd5644e66305d84d080017710f3b24d30b8/raven/raven_integrations/doctype/raven_incoming_webhook/raven_incoming_webhook.py#L67-L114) parses replies and reports a count. Check the deployed revision before enabling this mode.

Independent AI-assisted demonstration. No customer data, application code or access details are included.
