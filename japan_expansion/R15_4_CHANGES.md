# R15.4 country settlement repair

Continue the April 17 campaign with JAPAN_R15_4_CONTINUE_1942_APR17.eug. The original manual save remains untouched.

All 17 shared country settlements use one selected offer and one completion check. Territory authorisation runs immediately in the foreign AI country before the cession; no Japanese event is triggered for each province. The one Japan-side authorisation check is inlined. Local governments still perform their own withdrawal, access and support commands. Surrender thresholds, Chinese army rules, other wars and base ownership safeguards remain in place.

Failed creation and establishment no longer each queue their own failure/retry chain. An unsuccessful result offers reconsideration or permanent dismissal, without automatic retries. A puppet does not fail verification merely because redundant reciprocal-access records are absent. Neutral states still require reciprocal access. Existing Japanese puppets are recorded without remaking them, ending puppet status or changing their wars. Brunei and Sarawak no longer offer two identical puppet choices when no bases are reserved.

Occupation flags are maintained by generic AI-only events. Province authorisation uses documented generic events with an explicit AI recipient and zero delay; long conditions are stored once rather than copied thousands of times. The reserved AI_EVENT localisation is restored; technical foreign-country handlers use it rather than player-facing acknowledgements. Other countries retain their normal event notifications.

Starter army manpower is earmarked for its formations instead of being available for the puppet AI to spend on production first. The bounded package and deployment-site checks remain. Sarawak's undelivered two-division package is queued once, one hour after loading the repaired save. Already received armies, fleets and convoy pools are not awarded again.

Offline checks cover duplicate selections, failed transfers, empty manpower pools, stale occupation authority, puppet versus neutral access, unrelated wars, original event IDs, installed parity and unchanged unit definitions. No game or launcher was run. The cold tests model documented commands; they are not engine playtesting.
