# Japan Rising - R19

A human-Japan campaign for **Darkest Hour 1.05.2 + Blood and Iron v1.1**, beginning in 1933. Historical diplomacy through Pearl Harbor leads into alternative Pacific, Indian Ocean, Chinese, Soviet and American campaigns through 1950.

This is the **japan-rising** branch of `mohsinfd/a-union-before-midnight`. The India project remains on its existing branches; this branch contains the separate Japan mod.

R19 repairs German seasonal switching during US war, applies front/garrison policy across Axis campaign switches, improves North African/Greek/Nordic defence and domestic Axis logistics, and spaces Soviet AI reserves. It retains all R18 Japanese units. See [R19 changes and limits](japan_expansion/R19_CHANGES.md). These are offline-validated AI changes, not a promise of German survival to a particular date.

R18 consolidates Teishin with a free transport wing, adds affordable SNLF assault groups, Gekko night fighters and finite Kaibokan convoy support, clarifies Zero unlocks and separates patrol from strike aircraft. Ordinary transport costs/ranges and one early jet naval-bomber model are retuned for every country inside Japan Rising. See [the R18 scope](japan_expansion/R18_CHANGES.md) and [all unit statistics](japan_expansion/R18_UNIT_STATS.md). Start a new 1933 campaign; saves are not rewritten.

R17.2 corrects vulnerability benefits and drawbacks across all specialist upgrades. All 51 model entries were reviewed; prices and research gates remain unchanged. See [the corrections](japan_expansion/R17_2_CHANGES.md) and [full unit statistics](japan_expansion/R17_2_UNIT_STATS.md).

R17.1 removes added dark padding from unit cards, icons and research portraits. Existing saves remain compatible. See [the graphics fix](japan_expansion/R17_1_CHANGES.md).

R17 adds useful light mountain and motorised land formations, stronger assault infantry, clearly separated maritime search and strike aircraft, consequential cabinet choices, improved research with complete portraits, eighteen extra national IC and finite Yamato/Musashi production support. R16 recruiting and R16.1 background settlement processing remain. Start a new 1933 campaign. See [the guide](japan_expansion/R17_README.md) and [changes](japan_expansion/R17_CHANGES.md). Cold checks passed; no game was run.

## Download and install

Download the source ZIP from [Releases](https://github.com/mohsinfd/a-union-before-midnight/releases/tag/japan-rising-r19), or clone this branch:

```powershell
git clone --branch japan-rising --single-branch https://github.com/mohsinfd/a-union-before-midnight.git
```

You need your own **Darkest Hour** and **Blood and Iron v1.1** folders, Windows, and Python 3.11 or later. Pillow 12.3.0 is the tested image dependency. The game and foundation are not included.

Extract the ZIP to a folder you will keep, open PowerShell there, and run:

```powershell
powershell -NoProfile -ExecutionPolicy Bypass -File .\Install.ps1 -GameRoot "C:\Games\Darkest Hour" -BloodIronRoot "C:\Mods\Blood and Iron v1.1"
```

Alternatively, double-click **INSTALL.bat** and enter the two folder paths when prompted. The installer checks your local folders, clones the foundation into **Mods\Japan Rising JX1 Alpha2**, applies the mod, runs offline verification and creates a desktop shortcut. It **does not launch the game**. Close the game before installing; the builder refuses to overwrite a running session. The destination must be writable.

For a new campaign, start **1933 as Japan** through **Japan Rising JX1 Alpha2**. Confirm **R19** in the scenario and welcome event. R15.3 also works with existing Japan Rising saves; restart the game after installing. The installer does not repair campaign state. Keep the extracted source folder because the shortcut uses its launcher.

R15 adds three geography-based enemy reactions and five situational military choices, with one shared staff commitment, costly voluntary cancellation and guarded delivery/refunds. Recover after carrier losses, choose Pacific defence or an Indian Ocean expedition, and fund a follow-up army for America. All R14.1 event IDs and logic are preserved. See [the R15 walkthrough](japan_expansion/R15_README.md).

## R14 cold-review repairs

Tougher Chinese surrender requires no more than 60 surviving deployed formations alongside the territorial objectives. Delayed Chinese army replacement is removed. Coalition-safe settlements, recoverable US/Soviet talks, Hawaiian terms before acceptance, current-equipment American reserves and meaningful postwar agreements are included. All ten specialist families have expanded construction-stack comparisons; Matsu and emergency oil are retuned. See [the full change register](japan_expansion/R14_CHANGES.md).

## What is included

- Expanded economic, oil, manpower, production, diplomacy and country-settlement content.
- Fourteen specialist formation and equipment families, funded first issues, normal researched upgrades and distinct artwork. R18 adds SNLF assault groups, Gekko night fighters and Kaibokan convoy support, and pairs Teishin with transport aircraft.
- Reworked Japanese research teams, ministers and commanders.
- Island defence detachments and finite convoy support.
- Transport protection introduced in R13.1 assigns eight existing Allied screens to starting transport groups and shifts thirty AI construction profiles towards Destroyers. Fleet regrouping remains engine-controlled; permanent transport escorts are not guaranteed.
- Source, original generated artwork, complete event catalogue, audit tools and installation instructions. No game files, donor map/graphics payload, saves, credentials, crash dumps or temporary backup trees are bundled.

Read [the campaign overview](japan_expansion/README.md), [specialist costs/research/upgrades](japan_expansion/R13_UNITS.md), [transport AI changes](japan_expansion/R13_1_CHANGES.md), and [the current progress record](japan_expansion/PROGRESS.md).

## Verification and limits

The installer runs fresh specialist-delivery, enemy-AI, player-copy, China/peace/postwar/economic/R15 commitment regression and static checks, then compares actual installed event commands, models, artwork and loaded English with source before publishing a matching installation receipt. The release was checked without running Darkest Hour. Actual battle performance, convoy allocation, fleet regrouping and long-campaign stability remain playtest observations.

The repository contains historical audit and save-repair utilities for reference. **Install.ps1 is the supported installation path**; it does not run those older repair scripts. Device paths live in an ignored `japan_expansion/local_paths.json`; no developer image-cache access is required.

See [RIGHTS.md](RIGHTS.md) for original artwork and foundation provenance. The separate Germany mod is not part of this branch.
