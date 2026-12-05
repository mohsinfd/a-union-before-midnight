# R19 - Axis endurance and regional defence

See R19_CHANGES.md and R19_AI_AUDIT.json. Preserves R18 Japanese units; updates Axis AI switching, logistics and regional priorities. Start a new 1933 campaign.

# R18 - Airborne raids, island assaults and convoy protection

See R18_SPEC.md and R18_CHANGES.md. A new 1933 campaign is recommended. Transport balance changes apply to all countries within Japan Rising; the donor and other installed mods are not edited.

# R17.2 - Vulnerability direction corrected

All 51 active specialist model entries reviewed. See R17_2_CHANGES.md and R17_2_VULNERABILITY_AUDIT.json. Prices, unlocks and first issues are preserved.

# R17.1 - Artwork framing repaired

Unit cards/icons and research portraits have no added dark padding. Existing campaigns remain compatible. See R17_1_CHANGES.md and R17_1_ASSET_AUDIT.json.

# R17 - Forces worth building

See R17_README.md for the new campaign and R17_CHANGES.md for exact scope. This revision retains R16 recruiting and R16.1 background verification.

# R16.1 - Background verification

Country verification and repeated acknowledgements now run outside human Japan. See R16_1_CHANGES.md for scope and the remaining native outcome notices.

# R16 new-game overhaul

Reversible recruiting curve; native Indian government stages; cancellable country agreements; timed failure notices; attainable US negotiations; parallel paid programmes; conservative inherited data repairs. Cold validation is recorded in R16_COLD_AUDIT.json. No live game test.

# R15.7 autosave and entry-rights repair

Latest autosave migrated separately; originals preserved. Access is granted and checked before Indian withdrawal. Offline command-order tests; actual engine troop retention untested.

# R15.6 OCK endgame repair

India delayed handoff; attainable American terms; finite replacement/refining reserves; earlier paid fuel orders; lower Axis aid costs and OCK price credit. Original save preserved. Game not run.

# R15.5 sustainment and callback routing

Installed and verified without running the game. Load JAPAN_R15_5_CONTINUE.eug. See R15_5_CHANGES.md and R15_5_COLD_AUDIT.json.

# R15.4 country settlement repair

Shared country releases now use one choice and one result. Per-province player callbacks removed; native AI_EVENT text restored. Puppet verification accepts the actual puppet relationship. Starter defenders use earmarked recruits. Separate April 17 continuation prepared; original untouched. Game not run.

# R15.3 tooltip crash repair

Crash address exactly matches bytes 256-259 of the old Mixed Brigade tooltip. Specialist text now has strict byte limits; owned percentage text is format-safe. Gameplay and save hashes are checked against R15.2. No game launch.

# R15.2 purchase repair

Central native integer rendering repaired. Latest April 1936 autosave migrated without duplicate shipping, training rewards or oil contracts. Final cold and installation verification: R15_2_COLD_AUDIT.json. Game not run.

# R15.1 timing repair

Nagoya failure confirmed from the 1934 autosave. Shared elapsed-time repair installed; original save preserved and a separate repaired copy created. Final offline reconciliation: see R15_1_COLD_AUDIT.json. No game launched.

# Japan Rising R15 — ready for player testing

| Work | State |
|---|---|
| Three geography-based enemy reactions | Implemented; own budgets, safe hubs and targeted AI orders |
| Recovery after carrier or anchorage losses | Implemented; fleet/shore aviation and convoy/counterattack alternatives |
| Three competing strategic preparations | Implemented; China/fleet, Pacific/Indian Ocean, American army/home defence |
| Shared staff commitment and cancellation | Implemented; owner guards, private funding dates, costly voluntary stop |
| R14.1 preservation | All 2,941 prior event IDs and installed script signatures retained for verification |
| Independent cold review | Found and fixed mutable funding clock, client-control bypass and omitted pool recipients |
| Packet balance | Coherent researched/programme/minister stress comparisons; carrier package retuned |
| Install | Fresh audits pass; Steam target and shortcut verification |
| GitHub | Branch `japan-rising`; release `japan-rising-r15` |
| Game and long-campaign playtest | Not run; player test |

See R15_README.md and the three feature specifications for costs, gates and cascades. No saves are modified.
