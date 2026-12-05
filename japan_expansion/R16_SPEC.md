# R16 Japan campaign overhaul

New-game release for human Japan, 1933-1950, on Blood and Iron. No India overhaul code is imported. Existing saves are diagnostic evidence, not overwritten.

## Recruitment
The 1933 introduction adds 250 manpower and a 0.6 daily supplement. War with China raises that supplement to 1.5; war with Britain, America or the USSR raises it to 2.6. Rates replace one another. Recruitment falls to the peace rate when those wars end and rises again if renewed. Existing finite call-up waves and native mobilisation remain, but old 0.65/0.8 supplements are retired for new games. No province-population multiplier or free division spam.

## India
Selection records puppet/neutral policy and reserved Bombay only if actually controlled. Reciprocal entry rights are ordered first. A native AI poll then handles the Raj's withdrawal and country identity; it does not rely on an immediate nested callback. Japan confirms the selected relationship only when India exists and the Raj handoff is complete. India's AI applies access, minister and base commands. A final AI check records completion from the real puppet/base state. Legacy India receivers are retired without renumbering them. Missing stages cannot leave an unexplained permanent pending state: the country offer remains reopenable and cancellable, and a ten-day timeout produces one clear warning. Actual engine troop retention remains a runtime test.

## Shared country flow
Pending country offers remain visible with a stop option. One timeout marker per attempt is queued to an AI worker; no empty Japanese timer window. A completed agreement cannot create a failure notice. No automatic repeated retries, dissent for winning, or theatre settlements are added. China keeps its existing surrender and force-reorganisation rules.

## War economy and victory
The paid coal-to-oil programme becomes available with useful reserves remaining, retains energy/payment/delivery safeguards and cannot deliver twice. The finite daily refining reserve and reduced Axis aid prices remain. Major R15 programmes retain their own pending/receipt safeguards, but artificial global Army/Navy staff locks no longer block unrelated funded work. Paid aid remains optional and limited by its shipping interval.

American mainland negotiations remain available at 25 percent national territory lost and a western port. The 100-formation cutoff is removed. A human can still choose continuing conquest. The existing refusal sequence is retained, but renewed offers take 30 rather than 90 days; demand prices, acceptance weighting and treaty-transfer safeguards remain. Pacific armistice content is separate. No automatic white peace or surrender.

## Earlier reported issues retained and checked
Native integer callback IDs; queued maturity flags; equipped paid deliveries; no accidental brigade argument; named specialist upgrades and free first issues; minister traits and artwork; loaded English localisation; compact, format-safe tooltips; oil contracts and embargo closure; quarter-strength stationary island detachments; starter armies and convoy reserves; finite second enemy responses; stable existing event IDs. These are regression checks, not claims of engine playtesting.

## Exclusions and limits
No game launch. No automatic-convoy engine rewrite, guaranteed AI invasion coordination, guarantee of no redeployment on native peace/tag change, or claim of a days-long runtime test. Old India-player-specific complaints are not transplanted into Japan. Details of commands, gates and cascades are generated from the catalogue in EVENT_SPEC.md and events.json.
