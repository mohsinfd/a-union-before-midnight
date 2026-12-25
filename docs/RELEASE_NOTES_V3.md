# A Union Before Midnight

## V3.4.1 Open Beta Hardening

- Rebalanced `A National System of Science`: university autonomy now costs
  money and supplies, while all three branches receive smaller permanent
  research modifiers.
- Introduced a permanent-research budget and build gate. The conservative
  maximum is now 22% by 1940 and 34% by 1945; routine civic, diplomatic and
  crisis events no longer stack global research speed forever.
- Replaced the one-time treasury and manpower windfalls with conditional
  emergency measures. Fiscal stabilization now requires simultaneous cash and
  supply distress, applies a temporary industrial contraction and produces a
  1935-1938 debt settlement. Emergency reserves require war and severe losses.
- Added event-level affordability gates to all 23 mandatory events whose every
  action has a resource threshold. The validator rejects any future event that
  can open without a selectable action.
- Removed the light carrier from the submarine-navy commissioning branch and
  renamed its common keel programme to fit every doctrine.
- Required actual Comintern membership for Soviet war command.
- Reworked Imphal recognition to require war, a secure Burma frontier and
  Indian control of Singapore or Kuala Lumpur.
- Prevented the German and Japanese postwar settlements from both firing.
  Route settlements now require peace, a secure Delhi and the relevant active
  alignment; Japanese settlement also requires a Malayan objective.
- Reduced the Allied broad-basing windfall.
- Replaced the three confirmed swastika-bearing event images with original,
  symbol-free period reconstructions. Retired unrelated event art and
  non-Indian model overrides from the public overlay.
- Corrected stale player documentation and raised the audited inventory to
  210 entries: 41 decisions and 169 events.

## V3.4 Narrative and Decision Update

- Replaced the campaign's discarded working title with **A Union Before
  Midnight**, emphasizing the unexpectedly early transfer of power without
  tying the premise to one leader, ideology or region.
- Added a dedicated opening prologue grounded in the Round Table Conferences,
  the Poona settlement, the all-India federation debate and Britain's planned
  1933 constitutional White Paper. The exact December 1932 transfer remains
  explicit alternate history.
- Separated the independence prologue from the provisional-cabinet choice so
  the campaign premise is always the first Indian event.
- Audited all 209 V3 entries. The build now enforces 41 optional decisions and
  168 scheduled or reactive events through a row-by-row classification report.
- Converted the Arabian Sea Fleet, Bay of Bengal Fleet, carrier-keel,
  resource-resilience, rocket-centre and Indo-Soviet science appropriations
  from automatic one-option charges into player-timed decisions.
- Removed the unexplained cash and supply charge from the automatic
  commissioning of Arjan Singh's generation.
- Standardized `Finance the Long War` as a decision and made the 1941 Second
  War Budget a genuine wartime consequence of that authorization.

## V3.2 Crash, Government and Service Update

- Fixed the deterministic February 1934 crash. Army event `9270300` and
  three later force events requested B&I's disabled `anti_tank` brigade
  placeholder. Its missing display name caused the executable to call
  `strlen(NULL)` while drawing the production or deployment tooltip.
  All four requests now use the valid `tank_destroyer` brigade.
- The validator now reads `brigade_types.txt` and blocks every event-created
  division that uses a disabled, display-string-less brigade.
- Mahatma Gandhi is the constitutional Head of State in the federal
  Gandhi-Nehru settlement. Government decision buttons summarize their
  principal benefits, costs and political movement before selection.
- A save-compatibility event corrects Gandhi's office and Air Staff
  registration in campaigns saved before the invalid February army queue.
- The commander roster now uses researched land, naval and air traits,
  stronger but bounded maximum skills, plausible entry years, and no
  duplicate Rajendrasinhji, Shrinagesh or Mukerjee identities.
- Early B&I research coverage is based on the actual component tree rather
  than team skill alone. J. R. D. Tata covers foundational aircraft design
  and testing, Bengal Chemicals covers medicine, and the later staff
  colleges add amphibious, airborne, mechanised and mountain specialities.
- Automated coverage gates require useful matches in 1933, 1934, 1936 and
  1944 while preserving event-gated HAL, carrier, signals, rocket and atomic
  institutions.
- Every Indian map sprite now receives a distinct service palette: khaki
  personnel, rifle-green Gurkhas, olive armour, blue-grey aircraft with
  Indian markings, and steel-blue naval units. The validator measures the
  palette difference from each B&I donor instead of checking filenames only.
- Germany and Japan now have fully separate strategic campaigns. The Japanese
  route includes the China question, Bose and Azad Hind strategy, an Imphal
  compact, the eastern battle plan and a possible Delhi-Tokyo settlement.
- India can answer seven major prewar crises, including Abyssinia, Spain,
  China, Anschluss, Munich, Prague and Albania, and the invasion of Poland.
  Every response has a diplomatic consequence rather than being flavour text.
- Frontier, airborne, long-range penetration and Andaman marine charters add
  four distinct elite-force development lines.
- Airfield and naval-base programmes now use meaningful `+3`, `+6` or `+10`
  investments. Small one-level additions have been removed from V3 events.
- The opening reserve is now 2,500 money and 4,000 supplies. This preserves
  hard early choices without forcing the player to stop all research and
  production merely to survive the 1933-34 event sequence.
- All 31 technology teams now have bespoke team-specific art. Forty-four
  ministers and commanders have distinct portraits, with archival photographs
  separated from explicitly labelled plausible painted reconstructions.
- One hundred and one active minister, commander and technology-team
  assignments have a recorded historical basis, alternate-history
  embellishment and research source.

Darkest Hour was not launched during this build. Static, asset, balance,
simulation and deployment gates are used before the requested consolidated
in-game test.

## Release Summary

V3 rebuilds the India campaign on a clean, isolated event namespace while
preserving the stable Blood and Iron world. It turns the 1933 independence
premise into a full great-power campaign through 1964.

## Headline Features

- 210 India-focused entries across 25 modular event files.
- Five strategic universes: Allied, German, Japanese, Soviet and armed
  non-aligned.
- Seven Indian reaction chains for the major international crises of 1935-39.
- Stable full-cabinet government packages and a reworked 1936 mandate.
- Expanded land, naval and air leader rosters with staged promotion events.
- Thirty-one Indian technology teams, including medicine, carrier design,
  naval aviation, mechanized warfare, radar, rocketry and atomic science.
- Four elite-force charters for frontier troops, airborne forces, long-range
  penetration groups and Andaman marines.
- Three-fleet naval programme for the Arabian Sea, Bay of Bengal and deep
  Indian Ocean.
- Complete Indian formation and unit names across every supported land,
  air, naval, missile and nuclear-submarine class.
- Complete India-specific visual selection across regular and elite units:
  2,008 regular sprite descriptors, 18 Gurkha descriptors, 314 unit panels
  and 338 production icons.
- Corrected province names, selected terrain and transport values, and a
  resource distribution grounded in the subcontinent's actual production
  belts.
- Event-supported 10-18 air wings by 1940 before strategic-path bonuses.
- Common wartime home-front campaign from 1941 through 1945.
- Postwar elections, Asian diplomacy, border crises, Goa, Bandung, Suez,
  jets, missiles, space and 1964 succession content.

## Economic Curve

- Starting provincial IC: 39.
- Core 1933-1940 provincial IC range: 150-209.
- Representative middle route: 182.
- Wartime emergency industry: a further 22-24 provincial IC.
- Resource events expand coal, steel, oil, rare materials, refineries and
  transport in their correct Blood and Iron provinces.
- The opening treasury and supply reserve are calibrated against the complete
  1933-34 event ledger, including each affordable action path.

## Armed Forces

- Starting army: 46 formations, primarily inherited militia and district
  forces.
- Event-supported effective land range before ordinary queues and path
  bonuses: 67-108 by 1940.
- Event-supported air range: 10-18 wings by 1940.
- Event-supported naval range: 14-31 formations by 1940.
- Naval aviation ships: 0-2 by 1940 and 1-3 by 1942, depending on doctrine.
- Default formations use Roman-numbered Indian Army Corps, numbered Indian
  Air Groups and named or numbered naval task forces.
- Regional battle groups commission as BB + 2 CL, while the deep-ocean
  carrier group uses CV/CVL + 2 CA + 2 DD.
- Divisions, wings, missiles, surface ships, submarines and transports all
  have class-appropriate Indian naming pools.

## Indian Visuals and Elite Forces

- India no longer borrows the generic U02 map-sprite nationality or British
  unit panels through `country.csv`; it has explicit `IND` sprite, panel and
  icon namespaces.
- Proven Blood and Iron animation sheets are retained for engine stability.
  Indian-specific khaki, rifle-green, olive, air-service and naval palettes
  make the map sprites visibly different without changing frame geometry.
- Every inherited British model panel and production icon now has an Indian
  derivative marked by a compact roundel and tricolour service bar.
- Blood and Iron's native `d_05` Gurkha elite type is activated for sovereign
  India rather than being left behind a Britain-only recruitment decision.
- The 1934 Gurkha Settlement offers three meaningful doctrines: an expensive
  ready three-division corps, a Nepal-backed regimental production system,
  or a smaller cadre granting permanent Gurkha organization and morale.
- Twenty-four Gurkha division names support later player production.

## Province Pass

- Corrected spellings include Pakokku, Aizawl, Chittagong, Meerut,
  Bareilly, Bhubaneswar, Cuttack, Jabalpur, Indore, Visakhapatnam, Guntur,
  Jaipur, Udaipur, Kota and Kavaratti.
- Selected terrain now distinguishes coastal and river plains, Deccan
  uplands, hill country and tropical islands more accurately.
- Rangoon, Dhaka, Chittagong, Hyderabad, Visakhapatnam, Madras and Bangalore
  receive practical infrastructure corrections.
- Digboi oil, the Chota Nagpur coal and steel belt, Orissa chromite and
  central Indian manganese are represented by redistributing existing map
  output. No global oil, metal, energy or rare-material output was added.
- No new map province geometry was introduced; V3 remains compatible with
  Blood and Iron's established Map_1 topology.

## Strategic Paths

### Allied

Radar, naval aviation, anti-submarine warfare and combined commands with
Britain and the United States, balanced against basing rights and strategic
autonomy.

### German

Mechanized warfare, close air support and synthetic fuel, balanced against
blockade exposure, authoritarian pressure and the danger of Axis collapse.

### Japanese

Carrier warfare, marines and Asian naval cooperation independent of Berlin.
The route confronts China policy, Bose and the INA, Imphal strategy, Burma and
the terms of any Indian-led Asian settlement.

### Soviet

Heavy industry, armour, deep operations and scientific cooperation, balanced
against centralization, capital flight and pressure to follow Moscow's line.

### Armed Non-Alignment

An independent Delhi Pact, diversified technology suppliers and a balanced
deterrent force, with fewer subsidized transfers and greater self-financing.

## Government and Leadership

- Routine policy changes no longer repeatedly swap Gandhi, Nehru, Patel and
  Bose in and out of office.
- Complete ideology-compatible cabinets are appointed at genuine mandate
  and constitutional milestones.
- Historically plausible senior commanders enter earlier where the
  alternate independence timeline supports it.
- Arjan Singh begins as a junior air leader in 1939 rather than serving as
  air chief in 1933.

## Reliability Work

- Reserved event range: `9270000-9279999`.
- V3 flags use the `ind_v3_` namespace.
- Event-referenced AI files are checked for existence and valid force ratios.
- All province commands use a generated Map_1 registry and curated role map.
- Province overrides are rebuilt from guarded expected values and fail the
  build if the installed baseline differs.
- Province resource redistribution must conserve global map totals exactly.
- India naming tables are checked for coverage, duplicates and legacy
  British or misclassified names.
- The visual manifest checks every generated sprite bitmap and palette
  reference, requires a measurable colour difference from every sprite
  donor, and requires each Indian panel/icon to match its donor format.
- The three commissioned fleets are checked against their doctrine
  templates.
- Construction commands are checked against ownership, coast and beach
  requirements.
- Division queues are checked against official Darkest Hour command
  semantics and fixed-cost limits.
- Tech-team portraits are packaged locally and checked as 96x96 indexed
  BMPs.
- Every one of the 31 technology teams has a distinct generated source image
  and rendered hash. No team borrows another Indian person's portrait.
- The personnel manifest distinguishes 27 archival photographs from 17
  plausible painted reconstructions and records source and licence data.
- The historical-trait manifest must exactly cover all 101 active V3
  minister, commander and technology-team assignments.
- A deterministic prewar simulation checks dated event cadence, five mutually
  exclusive strategic routes, representative resource ledgers, seven global
  reactions and Japan/Germany separation through 1940.
- Source and deployed copies must both pass the validator.

## Compatibility

- Requires Darkest Hour 1.05.2 and the Blood and Iron v1.1 foundation.
- Requires a new 1933 game.
- V2 saves are not supported.
- Other mods that replace the 1933 scenario, India data or Blood and Iron
  global event files are not supported.

## Test Status

Static validation, economy, industrial balance, force-plan and deterministic
prewar simulation gates pass with zero validator errors or warnings. The first
release candidate still requires one consolidated in-engine campaign test;
the automated tools cannot reproduce every closed-source engine behavior.
