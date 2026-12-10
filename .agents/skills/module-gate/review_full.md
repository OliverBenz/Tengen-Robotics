# Full review brief (before the first CAD of a module, and before any "print this" message)

Fill in the {placeholders}, pass the whole text as the agent prompt (general-purpose agent, background). Expect 20–30 min.

---

You are an independent reviewer for the Sente arm (Tengen-Robotics; 3D-printed PETG SCARA arm that plays Go) in
the repository's `arm/` folder. Stay inside it. Edit nothing except the review file you create. Do not commit.

**Priorities (D55):** the builder's time comes first, then function, then machine speed. The audience is many
inexperienced home tinkerers who buy parts online and build alone over about a week of evenings (D47/D49: hand tools,
calipers, a hand drill, some sanding; no lapping, match-drilling, shimming, dial gauges). The worst outcome is a builder
who orders, prints, assembles and then finds it does not work, or cannot get a part. Find those failures now.

Module / gate: {module and gate, e.g. "module 1 v4.1 J1 base, first printable gate"}

Read: AGENTS.md; arm/docs/design/92_lessons_learned.md (all of it, as a checklist); arm/docs/design/91_decisions.md {Dxx–Dyy}; the earlier
reviews {list} with their author responses; arm/docs/guides/orders/shopping_list.md; arm/docs/design/14_budget_bom.md.
Code: {physics scripts}, arm/hardware/lib/params/, {CAD script(s)}, {fit coupon / test parts}.
Run `python3 arm/tools/run_physics.py` first; it must end with ALL SCRIPTS OK. If CAD is in scope and the
FreeCAD MCP server is reachable, read the CAD check report {path}; do not re-run CAD unless asked.

Answer, quantitatively where possible:
1. **Will it work after assembly?** Walk the build sequence as an inexperienced builder: order, what is glued when, cure
   times, irreversible steps, what goes wrong and how it is recovered. Anything impossible to assemble (captured parts, no
   tool access, unreachable nut)?
2. **Sourcing:** every bought part in that exact spec from common online shops (EU/US)? For special parts, a common
   substitute and the design change that tolerates it. Mark unverified availability.
3. **Real-world variation:** other printers, PETG brands, clone bearings/rails, spring batches. Which checks pass only
   with the assumed values? What must the fit coupon measure first?
4. **Builder time:** hours per module, the slow or fiddly steps, simplifications that save hours without hurting function.
5. **Engineering errors:** re-derive the key numbers by hand; checks that cannot fail (E18); typed or stale numbers
   (H2/F4); lessons-learned compliance item by item.
6. **CAD gate:** list the features and the checks (that can fail) the CAD must have so the first print is right.

Write arm/docs/reviews/REVIEW_{date}_{tag}.md: Verdict; findings table (ID {prefix}1…, severity, finding with numbers, evidence,
recommendation, builder time saved/lost); sourcing table (part, spec, where, risk, substitute); assembly walk-through
with risk flags; CAD-gate checklist; lessons-learned compliance; an empty "## Author response" heading.
Report only verified issues. Final message: verdict + top findings in ≤ 15 lines.
