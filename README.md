# TraceCraft work samples

[Open the interactive portfolio](https://jclaragon.github.io/tracecraft-code-qa/) or open `index.html` locally. These are independent examples prepared for JCL Aragón with OpenAI Codex. The demos use fictional records, local files and public code. They require no client credentials.

## Try a sales import twice

On the [sales replay panel](https://jclaragon.github.io/tracecraft-code-qa/#replay-title), select **Repeat**. The second import keeps three rows even though sale 002 occurs twice and the same customer made two different purchases. Select **Correct** to update one buyer email and check the manual note. The three scenarios mirror [the Python fixture](examples/sales_replay/replay.py).

[Inspect the replay and recovery tests](examples/sales_replay/README.md) or [compare two CSV exports](https://jclaragon.github.io/tracecraft-code-qa/examples/sales_replay/check.html). Use the fictional examples first. The checker compares sale IDs in browser memory. A separate local test simulates a lost response midway through importing 1,000 fictional sales. It uses SQLite to model the destination. Live Airtable and Gumroad accounts are outside the simulation.

## Reproduce a result

| Project | What to check |
| --- | --- |
| [Browser selection](examples/editor_copy/README.md) | Reproduce eight copy errors and compare 70 cases after the change. |
| [Grease Pencil](examples/blender_strokes/README.md) | Follow stroke IDs when two Blender strokes trade places and become meshes. |
| [Bank reconciliation](examples/conciliacao/README.md) | Review ambiguous payments in a Portuguese-language example. |
| [Issue digest](examples/github_issue_digest/README.md) | Export public GitHub issues to JSON and CSV using Python. |
| [c-ares contribution](https://github.com/c-ares/c-ares/pull/1484) | Inspect allocation-failure tests and upstream CI. Maintainer review is pending. |
| [Motion study](https://jclaragon.github.io/tracecraft-code-qa/#motion) | Watch the same original animation at 1280 × 720 and 720 × 1280. NODO is a fictional product. |

## Project inquiries

[Compare prices and scope](https://jclaragon.github.io/tracecraft-code-qa/#services) · [Cotizar en español](https://github.com/jclaragon/tracecraft-code-qa/issues/new?template=cotizacion.yml)

Usa datos ficticios en los formularios públicos. Si nos conociste en otra plataforma, mantén allí la conversación y los pagos.

For direct inquiries, [describe a similar project](https://github.com/jclaragon/tracecraft-code-qa/issues/new?template=work-request.yml). This form is public. Share only a sanitized example. For work arranged through a freelance platform, keep communication and payment on that platform.

| Scope | USD | Included |
| --- | ---: | --- |
| One reproducible software defect | 50 | One package, a focused patch in Python, JavaScript or TypeScript, regression test and run instructions. Target delivery in 24 hours. |
| Motion titles | 60 | Up to three text cards in 15 seconds, one vertical or landscape MP4 and editable Python source. Target delivery in 48 hours. |
| Sales import test | 50 | Replay up to 1,000 fictional sales and check for missing or duplicate rows after a restart. Includes a Python test and an HTML report. |
| Subtitle timing after cuts | 55.56 | One English or Spanish SRT with up to 300 cues and 20 retained sections. Get SRT, WebVTT, a cut log and a script. Straight cuts only. |
| Blender Geometry Nodes test | 100 | Check one Grease Pencil or mesh behavior with a small Blender scene and a repeatable Python test. |
| 3D animation contact check | 225 | Check a slipping grip or sliding feet in one GLB, up to two six-second clips. Get four views, frame numbers and measured distances. |
| One REST integration | 500 | Up to three endpoints in an existing Python or Node.js project, agreed authentication, error handling, tests and setup notes. Schedule by scope. |

The forms also accept custom requests. One revision is included for the listed scopes. Delivery windows start once scope, inputs, access and funding are confirmed. Third-party API charges are separate. One active delivery at a time.

## Local preview

Run `python3 -m http.server 8765 --bind 127.0.0.1` at the repository root and open [the local preview](http://127.0.0.1:8765/). The site uses static HTML, CSS, JavaScript and local media. The source code and original sample assets are MIT licensed.
