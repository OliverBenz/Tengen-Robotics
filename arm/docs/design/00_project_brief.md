# Project brief

The starting requirements (2026-11-24) and the targets added during the design. Each point links to the decision that
settled it.

## Goal

A **SCARA arm that picks and places Go stones** on a 19 × 19 board and on smaller boards (13 × 13, 9 × 9), playing
against a human.

- The robot sits **opposite the human player** and never enters their side; its movement path stays clear of them (D12).
- Stones come from **printed trays** beside the robot's base, not from bowls; the player pours loose stones in and never
  handles single stones for the robot (D13, D18).
- Boards vary in size and flatness: the design copes with boards slightly larger or smaller than nominal and calibrates
  the board position in software (D6, D44).

## Targets

- **Stable, fast and maintainable by a hobbyist, as cheap as possible within those three.**
- Speed: **≤ 2 s per stone** on average over the board (D48).
- Cost: about **250 € per robot**, filament included; a guide, not a hard limit (D47, D49).
- Buildable at home by an inexperienced tinkerer with hand tools in about a week of evenings (D47, D49, D55, D63).

## Mechanical preferences

1. **Preferred:** the arm plane stays at a fixed height, and a **Z axis at the front of the arm** lifts and lowers the
   gripper (adopted: D20).
2. Acceptable fallback: a Z axis at the base that lifts the whole arm.

## Manufacturing

- Printed parts in **PETG**, each fitting a **256 × 256 × 256 mm** printer bed (Bambu Lab A1), with part sizes kept
  moderate and tolerances not too tight (D2).
- Bought parts are standard items from common online shops (D55).

## Originality

All designs are original and open source. No third-party or commercial product designs are copied; outside ideas are
loose guidelines only and are re-derived from these requirements ([03_ideas.md](03_ideas.md), D8, D9).

## Out of scope for v1.0

Board recognition, game logic and the user interface belong to [Tengen-Go](https://github.com/OliverBenz/Tengen-Go).
Board clearing at the end of a game is deferred (D19). The mechanics leave room for a camera mount.
