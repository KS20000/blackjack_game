---
version: 1
slug: "web-simulator-js"
primary_target: "web/simulator.js"
related_targets: ["web/index.html"]
---

# Surface: the Monte Carlo simulator

Scope: the Simulator view of `web/index.html`, built in `web/simulator.js`. Visitor mode: Operate. Desktop first, must
work on phones. Audience and job: curious players and strategy fans run the CLI's whole Monte Carlo (house edge,
session outcomes, first real session, card counting, Kelly sizing, comparison with the previous run) under the same
house rules as the table, change a rule, run again and see what the change did. Run size: Quick / Standard / Deep
presets plus exact hands and pool fields. Must not feel like a wall of numbers, slow with no feedback, too technical,
or hide the noise: every estimate carries its 95% range, every section opens with a plain-English answer.
Unresolved: whether to keep runs between visits.

## Direction contract

THESIS: A run is read against the previous one, so a rule change shows what it did to your money and whether that is
real or within the noise. Refuses the stats dashboard of isolated numbers with no before and no takeaway.

OWN-WORLD: The table's Printed Felt: leather rail chrome, results printed on baize panels in cream, gold for the
typical (median) session and changed rules, chip red for broke and losses, Cinzel only for section labels, tabular
Atkinson figures with their ± noise in faded print.

STORY: The visitor sees the rules in force, picks a size and runs; a progress line says which step is running. They
read a one-sentence verdict, then this run beside the last: edge, typical ending, ahead, broke, each change marked
real or within the noise; then counting and Kelly on the same hands, each with its plain answer first.

FIRST VIEWPORT: One run bar under the top bar: Quick / Standard / Deep segmented control, the size it means and its
time (the step line and a thin gold progress rule while running), Exact size, gold Run button at the right; below it the
rules in force as chips (the three felt lines, the bankroll, and any rule changed since the last run with a gold dot;
the rest behind "+N more"), Edit rules. Below: a headline sentence naming the change, the edge from/to, and the money
effect marked in red or gold, then two felt columns, Previous run and This run, each with four figures carrying their 95%
range and its bankroll fan chart (gold median line). With no previous run, This run takes two thirds and a dashed
placeholder holds the Previous slot (deliberate: it shows where the comparison will land and says what to change).
Counting and bet sizing start at the fold; where sessions ended and the game itself follow.

FORM: Before and after, position 4 of my ordered list (the roll's lead, locked by the user). seed:d5ef2e8beeae2f93.
Signature move: the paired felt columns, with a verdict line naming the rule that changed and whether its effect
beats the noise.

FINISH: unreviewed and undocumented is unfinished; this build ends with the finish review, the verdict, DESIGN.md, and every shipping raster carrying its provenance
