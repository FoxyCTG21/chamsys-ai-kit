---
name: chamsys-troubleshoot
description: Diagnose problems on ChamSys MagicQ/QuickQ systems (no DMX output, fixtures not responding, Art-Net/sACN not received, remote or OSC not working, wrong playback behaviour, media server issues, show file or software errors) by gathering symptoms and checking them against the official docs. Use when the user reports something not working with MagicQ, QuickQ, MediaMaster or GeNetix. Triggers in Spanish too - "no sale DMX", "no responde MagicQ", "falla la consola".
---

# ChamSys troubleshooting

Companion to the `chamsys-docs` skill: use its search workflow for every lookup.

## Procedure

1. **Collect facts** (ask only what is missing, in one message):
   product + exact software version, console model or PC/Mac, what changed recently, expected vs. actual behaviour, whether it fails on all fixtures/universes or some, network layout (IPs, switch, nodes), protocol (DMX direct, Art-Net, sACN, OSC, MIDI, timecode).
2. **Split the chain** and test each link, from the source outward:
   show/programming -> playback/output enabled -> patch (universe/address/mode) -> output settings (protocol, universe mapping, network interface) -> network/cable/node -> fixture (address, mode, power).
   Ask for the result of one cheap test per link instead of many guesses.
3. **Search the docs** per suspected link (`chamsys_search "<symptom or setting>" -c <product>`), open the page, and cite it.
4. **Propose the smallest reversible fix first.** Warn before anything destructive (deleting patch, resetting the console, overwriting a show file, firmware or software downgrade). Always recommend saving/backing up the show first.
5. **Ask for the outcome** and iterate. If the docs have no answer, say so and suggest contacting ChamSys support or the official forum, with the facts gathered in step 1 as a ready-to-send summary.

## Rules

- No invented menu paths or settings: if not in the docs, say "not confirmed in the docs".
- Check version-specific behaviour against the change notes pages for that product.
