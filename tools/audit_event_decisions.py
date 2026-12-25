#!/usr/bin/env python3
"""Audit and document the India event-versus-decision contract."""

from __future__ import annotations

import csv
import pathlib
import sys

from validate_v3 import atom, find_blocks, find_top_level_blocks, integer, read_text


ROOT = pathlib.Path(__file__).resolve().parents[1]
EVENT_ROOT = ROOT / "db" / "events" / "india_v3"
REPORT_PATH = ROOT / "docs" / "event_decision_audit.csv"
SUMMARY_PATH = ROOT / "docs" / "EVENT_AND_DECISION_DESIGN.md"

# Decisions are optional authorizations that may be deferred. Everything else is
# a scheduled dilemma, external reaction, implementation step, or milestone.
EXPECTED_DECISIONS = {
    9270200,
    9270201,
    9270202,
    9270203,
    9270204,
    9270205,
    9270300,
    9270301,
    9270302,
    9270303,
    9270304,
    9270305,
    9270306,
    9270340,
    9270341,
    9270342,
    9270343,
    9270401,
    9270402,
    9270403,
    9270404,
    9270405,
    9270406,
    9270407,
    9270410,
    9270420,
    9270430,
    9270501,
    9270503,
    9270505,
    9270600,
    9270601,
    9270602,
    9270791,
    9271104,
    9271105,
    9271106,
    9271210,
    9271408,
    9272211,
    9272406,
}


def classification_reason(event_id: int, filename: str, is_decision: bool) -> str:
    if is_decision:
        if 9270200 <= event_id <= 9270205:
            return "Optional national investment authorization; the player may defer it."
        if 9270300 <= event_id <= 9270306:
            return "Optional armed-forces programme authorization."
        if 9270340 <= event_id <= 9270343:
            return "Optional elite-formation authorization."
        if 9270401 <= event_id <= 9270430:
            return "Player-initiated diplomatic, alliance, or accession initiative."
        if event_id in {9270501, 9270503, 9270505}:
            return "Optional wartime economic authorization."
        if 9270600 <= event_id <= 9270602:
            return "Optional advanced or postwar strategic programme."
        if event_id == 9270791:
            return "Optional authoritarian action with controlled political risk."
        if event_id in {9271104, 9271105, 9271106}:
            return "Costly fleet stage that the player must be able to fund and time."
        if event_id == 9271210:
            return "Optional long-range research complex requiring a major appropriation."
        if event_id == 9271408:
            return "Optional resource-resilience investment requiring a major appropriation."
        if event_id == 9272211:
            return "Optional expeditionary command authorization."
        if event_id == 9272406:
            return "Optional international scientific partnership."
        return "Optional player-initiated strategic authorization."

    if filename == "00_bootstrap.txt":
        return "Campaign premise or mandatory transfer-of-power settlement."
    if filename in {"10_politics.txt", "12_society.txt"}:
        return "Time-bound constitutional or social settlement that the state must resolve."
    if filename == "20_development.txt":
        return "Automatic milestone reached after the player-authorized development chain."
    if filename == "21_fallbacks.txt":
        return "Automatic continuity, compatibility, or missed-decision fallback."
    if filename == "22_resources.txt":
        return "Scheduled implementation choice within the national resource programme."
    if filename in {"31_air_force.txt", "32_navy.txt", "33_command_research.txt"}:
        return "Implementation conference, service review, or milestone after a military authorization."
    if filename == "40_diplomacy.txt":
        return "Foreign reply or mandatory grand-strategy conference."
    if filename in {
        "41_allied.txt",
        "42_axis.txt",
        "43_soviet.txt",
        "44_non_aligned.txt",
        "45_japan.txt",
        "47_revisionist_aftermath.txt",
    }:
        return "Consequence, crisis, or settlement within the chosen strategic path."
    if filename == "46_world_reactions.txt":
        return "External world event requiring an Indian response."
    if filename in {"50_wartime.txt", "51_theatres.txt", "52_home_front.txt"}:
        return "War-triggered crisis, operational review, or consequence of an earlier authorization."
    if filename in {"60_postwar.txt", "61_cold_war.txt"}:
        return "Scheduled election, postwar settlement, international crisis, or programme review."
    if filename == "62_victory.txt":
        return "Automatic campaign milestone or final scorecard."
    return "Scheduled event or automatic consequence."


def direct_costs(action_text: str) -> list[str]:
    costs: list[str] = []
    for command in find_blocks(action_text, "command"):
        command_type = (atom(command.text, "type") or "").lower()
        value = integer(command.text, "value")
        if command_type in {"money", "supplies", "manpowerpool"} and value is not None and value < 0:
            costs.append(f"{command_type} {value}")
    return costs


def main() -> int:
    rows: list[dict[str, str | int]] = []
    errors: list[str] = []
    seen: set[int] = set()

    for path in sorted(EVENT_ROOT.glob("*.txt")):
        for event in find_top_level_blocks(read_text(path), "event"):
            event_id = integer(event.text, "id")
            if event_id is None:
                errors.append(f"{path.name}:{event.line}: event has no numeric id")
                continue
            seen.add(event_id)
            is_decision = bool(find_blocks(event.text, "decision"))
            expected = event_id in EXPECTED_DECISIONS
            if is_decision != expected:
                errors.append(
                    f"{event_id} in {path.name} is an "
                    f"{'decision' if is_decision else 'event'}, expected "
                    f"{'decision' if expected else 'event'}"
                )
            if is_decision and not find_blocks(event.text, "decision_trigger"):
                errors.append(f"{event_id} is a decision without decision_trigger")

            actions = [
                blocks[0]
                for letter in "abcd"
                if (blocks := find_blocks(event.text, f"action_{letter}"))
            ]
            costs = direct_costs(actions[0].text) if len(actions) == 1 else []
            if not is_decision and costs:
                errors.append(
                    f"{event_id} is a one-option automatic event with direct costs: "
                    + ", ".join(costs)
                )

            rows.append(
                {
                    "id": event_id,
                    "file": path.name,
                    "title": atom(event.text, "name") or "",
                    "classification": "decision" if is_decision else "event",
                    "actions": len(actions),
                    "reason": classification_reason(event_id, path.name, is_decision),
                }
            )

    missing = EXPECTED_DECISIONS - seen
    if missing:
        errors.append("Expected decision ids are missing: " + ", ".join(map(str, sorted(missing))))

    REPORT_PATH.parent.mkdir(parents=True, exist_ok=True)
    with REPORT_PATH.open("w", encoding="utf-8", newline="") as stream:
        writer = csv.DictWriter(
            stream,
            fieldnames=("id", "file", "title", "classification", "actions", "reason"),
        )
        writer.writeheader()
        writer.writerows(sorted(rows, key=lambda row: int(row["id"])))

    event_count = sum(row["classification"] == "event" for row in rows)
    decision_count = sum(row["classification"] == "decision" for row in rows)
    SUMMARY_PATH.write_text(
        "\n".join(
            [
                "# Event and Decision Design",
                "",
                "## Player-facing rule",
                "",
                "A **decision** is an optional authorization the player may defer until the",
                "political, military or economic moment is right. Its cost and prerequisites",
                "must be visible before it can be selected.",
                "",
                "An **event** is something the government cannot quietly postpone: the transfer",
                "of power, a constitutional deadline, an external crisis, a foreign reply, an",
                "implementation dispute, or a milestone caused by an earlier decision.",
                "",
                "Automatic one-option events may deliver consequences or rewards, but they may",
                "not silently deduct money, supplies or manpower. Costly single-path programmes",
                "must be decisions.",
                "",
                "## Audit result",
                "",
                f"- Entries reviewed: {len(rows)}",
                f"- Decisions: {decision_count}",
                f"- Events: {event_count}",
                f"- Classification errors: {len(errors)}",
                "",
                "The row-by-row assessment is in `event_decision_audit.csv`.",
                "",
                "## Historical premise",
                "",
                "The opening divergence grows from real constitutional pressure points: the",
                "1930-1932 Round Table Conferences, the 1932 Poona settlement, the proposed",
                "all-India federation, and the British White Paper process that began in 1933.",
                "The early transfer of sovereignty, its exact coalition and its terms are",
                "deliberate alternate history.",
                "",
                "Research anchors:",
                "",
                "- UK Parliament, 1931 Indian Round Table Conference:",
                "  https://www.parliament.uk/about/living-heritage/evolutionofparliament/legislativescrutiny/parliament-and-empire/collections1/collections2/1931-round-table-conference/1931-indian-round-table-conference1/",
                "- Hansard, 7 February 1933, planned constitutional White Paper:",
                "  https://api.parliament.uk/historic-hansard/commons/1933/feb/07/round-table-conference",
                "- Gandhi Smriti chronology, Gandhi-Irwin and Poona settlements:",
                "  https://www.gandhismriti.gov.in/more/chronology-mahatma-gandhi",
                "",
            ]
        ),
        encoding="utf-8",
    )

    print(
        f"Event/decision audit: {len(rows)} entries, "
        f"{decision_count} decisions, {event_count} events"
    )
    print(f"Wrote {REPORT_PATH}")
    print(f"Wrote {SUMMARY_PATH}")
    if errors:
        for error in errors:
            print(f"ERROR: {error}", file=sys.stderr)
        return 1
    print("Event/decision audit passed.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
