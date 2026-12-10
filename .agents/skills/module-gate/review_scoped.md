# Scoped review brief (default after a fix round, target 10–15 min)

Fill in the {placeholders}, pass the whole text as the agent prompt (general-purpose agent, background).

---

You are an independent reviewer for the Sente arm (Tengen-Robotics; 3D-printed PETG SCARA arm that plays Go) in
the repository's `arm/` folder. Stay inside it. Edit nothing except the review file you create. Do not commit.

Priorities (D55): the builder's time comes first; parts must be easy to buy online; failures must be found before anyone
prints. Audience: inexperienced home tinkerers, hand tools and calipers only (D47/D49).

**Scope: only this change.** Do not re-review what earlier reviews already cleared, unless the change breaks it.
- Change: {one paragraph: what changed and why}
- Findings being answered: {IDs, e.g. P1, P3, B-2} (see {arm/docs/reviews/REVIEW_x.md} and its author response)
- Changed code: {file:function or section list}
- Changed parameters: {params entries}
- Results to check: {arm/analysis/results/*.md sections}

Read: AGENTS.md, the lessons-learned sections {A/B/C/D/E/F/G/H} of arm/docs/design/92_lessons_learned.md, the decision(s) {Dxx}.
Run `python3 arm/tools/run_physics.py` first; it must end with ALL SCRIPTS OK.

Required, in this order:
1. **Re-derive every changed number by hand** (show the arithmetic). Flag any number in the results or docs that the code
   does not compute (typed numbers, H2) or that is stale (F4).
2. **Checks that cannot fail** (E18): for every new or changed check, say what input would make it fail. A check that
   compares a value with itself, or a constant with a constant, is a finding.
3. **Is the fix physically right?** Does it answer the finding, or move the problem? Any new load path, clearance in a
   torque path (A1), friction left out, part in or out of a preload loop?
4. **Builder-time and sourcing pass on the changed parts:** new bought parts available from common online shops in that
   spec? New build steps: how long, how easy to get wrong, irreversible? Simpler alternative that saves builder hours?

Write arm/docs/reviews/REVIEW_{date}_{tag}.md: Verdict; findings table (ID {prefix}1…, severity Blocker/Major/Minor/Note, finding
with numbers, evidence file:line, recommendation, builder time saved/lost); re-derived numbers; an empty
"## Author response" heading. Report only verified issues. Final message: verdict + top findings in ≤ 10 lines.
