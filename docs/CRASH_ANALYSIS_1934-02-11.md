# India V3 February 1934 Crash Analysis

## Evidence

- Preserved failure state:
  `docs/save-backups/1934-02-11-tooltip-crash-v31/`
- Last safe autosave date: 1 February 1934.
- Crash dump exception: `0xc0000005` at executable address `0x006262ff`.
- Faulting instruction: `repne scasb` with `EDI = 0`, equivalent to a
  `strlen(NULL)` while the engine was composing a unit or brigade tooltip.
- The tooltip lookup requested brigade registry index 5.
- Index 5 is `anti_tank` in `db/units/brigade_types.txt`.

## Root Cause

Blood and Iron deliberately leaves the `anti_tank` brigade type disabled. Its
registry block has `list_prio = -1` but no `type`, `name`, `short_name`, `desc`
or `short_desc` strings. The underlying model file can still be parsed, so an
event can place this invalid attachment in the production queue without an
immediate parser error. Drawing the resulting production or deployment tooltip
then dereferences its missing display name.

Event `9270300`, *Rebuild the Indian Army*, fired after 1 February 1934. Its
mobility action queued an infantry division with `value = anti_tank`. Three
later V3 force events used the same disabled placeholder.

## Repair

- Replaced all four V3 `anti_tank` attachments with B&I's enabled
  `tank_destroyer` brigade.
- Extended `tools/validate_v3.py` to parse `brigade_types.txt` and reject
  event-created divisions using any brigade without complete display strings.
- Searched every loaded event and scenario file for remaining
  `build_division` or `add_division` commands using `anti_tank`; none remain.

## Save Recovery

The preserved 1 February autosave has `ind_v3_army_reform = 0`, so it predates
the event choice and does not contain the invalid attachment queue. It is the
correct recovery save. A later save made after selecting the mobility action
should not be used.

Darkest Hour was not launched during this repair. The source build and the
deployed Steam copy both pass the static validator, economy gate and force-plan
gate; the next required check is the user's in-engine continuation from the
1 February autosave.
