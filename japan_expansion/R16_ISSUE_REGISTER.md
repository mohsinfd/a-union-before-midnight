# R16 issue register

Status distinguishes new changes, retained verified work and unresolved runtime behaviour.

- **Sustained manpower** — changed: New 1933 reserve and reversible peace/China/major-war supplements replace stacking temporary daily grants.
- **India selection stalls** — changed: Native polled Raj, Japanese confirmation and Indian local stages replace legacy immediate callbacks.
- **No-op India response** — changed: Old India receivers are retired; the new confirmation requires the actual successor government.
- **Troops sent home on peace** — improved_runtime_unverified: Both access directions are ordered before withdrawal and renewed after identity change; engine troop retention is not certified.
- **Pending country offers disappear** — changed: All 17 country offers reopen while pending, with an explicitly permanent stop action.
- **Silent failed settlements** — changed: One delayed warning per attempt names the unfinished agreement; completion blocks the warning.
- **Repeated acknowledgement spam** — retained_checked: AI_EVENT token and AI-recipient bookkeeping retained; new clocks are AI-only.
- **US army growth blocks peace** — changed: The 100-formation cutoff is removed; territory and western-port requirements remain.
- **US refusal wait is too long** — changed: Actual refusal return commands use 30 days, including generic AI routing.
- **Bureaucratic global programme limits** — changed: Unrelated R15 orders can run concurrently; per-project payment/pending receipts remain.
- **Paid orders never arrive** — retained_checked: Native numeric targets and saved maturity callbacks retained; custom dispatch targets are validated.
- **New units at zero strength** — retained_checked: Japanese direct awards retain explicit named strength restoration; no unit-model stats are nerfed.
- **Accidental naval brigades** — retained_checked: Direct Japanese award commands are checked for unintended positive brigade arguments.
- **Unique units/upgrade paths** — retained_checked: Existing ten specialist classes/attachments, research gates, free first issues and model artwork retained.
- **Ministers and teams** — retained_checked: Existing expanded personnel, traits, team coverage and loaded model/portrait assets retained; no India-player rosters imported.
- **Unreadable text / unknown names** — retained_checked: Loaded English, owned format safety, compact specialist tooltips and editorial vocabulary checks retained.
- **Puppets without forces or shipping** — retained_checked: Common finite starter kit, earmarked defence manpower, stocks and civilian convoy pools retained.
- **Oil scarcity and aid costs** — retained_checked: Earlier paid conversion orders, finite refining reserve and reduced optional Axis shipments retained.
- **Unscreened AI transports** — engine_limit: Existing initial grouping and construction protections retained; native later regrouping is not guaranteed.
- **Automatic island oil/supply convoys** — engine_limit: No fabricated engine allocator replacement; convoy demand and assignment still require engine playtesting.
- **Invalid inherited mobilisation dates** — foundation_repair: AI mobilisation day=30 deadlines are normalised to valid day=29.
- **Invalid Soviet partition region** — foundation_repair: Zabaikalye is ceded as its actual map area rather than a nonexistent region.
- **Missing British defence AI** — foundation_repair: Missing profile is supplied using the shipped Channel-protection profile.
- **Invalid starting DD torpedoes** — foundation_repair: Existing small torpedo attachments become legal on destroyers; no model statistics or extra ships are added.
- **India-player event/color complaints** — out_of_scope: Japan remains separate from the Indian overhaul. Delhi politics, Nepal/Bhutan and indigo/jade map requests are not imported.
