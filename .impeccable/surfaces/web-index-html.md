---
version: 1
slug: "web-index-html"
primary_target: "web/index.html"
related_targets: []
---

# Surface: the play table (lobby + table)

Scope: `web/index.html` lobby (rules sheet) and table (play). Visitor mode: Operate. Desktop first, must work on phones.
Audience and job: curious players, strategy enthusiasts, portfolio viewers; set the rules, then play every CLI move
(hit, stand, double, split, surrender, insurance, bots, several hands, house role) quickly. Constraints: engine is the
Python code via web_api; never real money; WCAG 2.1 AA; first screen is the rules lobby; must not feel slow, lifeless
or hide the rules. Unresolved: whether to persist rules or bankroll between visits.

## Direction contract

THESIS: The felt prints the house rules in its arc, as a real table does, so the rules you set are literally on the table
at all times. Refuses the generic centred card-game app whose rules hide in a settings sheet.

OWN-WORLD: Deep baize green field with a faint woven grain, silkscreen-cream lettering and outline arcs, gold for the
active hand and the primary action, chip red for losses, cardstock-white cards with drawn SVG suits, bets as
denomination-coloured chips. Engraved roman caps (Cinzel) for the arc and headings; Atkinson Hyperlegible for the
interface; tabular figures for money.

STORY: The visitor sets rules on the sheet and watches the felt reprint them, deals, plays with only legal moves offered,
reads each result with the rule that decided it, and sees the bankroll move. They always know which rules are in force.

FIRST VIEWPORT: Top bar: name, Table / Simulator, bankroll (only while a game runs: before one, the starting bankroll is
a sheet field). Lobby: left two-thirds a felt preview whose arcs reprint live, betting circles along its bottom; right
third the rules sheet in chapters, "Take a seat" pinned at its foot. Table: full-width felt with the same lettering on
flatter arcs, dealer cards above it, seats along a curve at the bottom, each on its printed betting circle with its
chips, the active hand ringed in gold; move buttons in a fixed bar directly under the felt (deliberate: one stable
place for fast repeated play and the H/S/D/P/R keys, since hands move as they split); round log in a side rail.

FORM: Printed Felt, position 1 of my ordered list (taken as IMPECCABLE'S PICK over the assigned direction, by the user).
seed:68d962235cae1f8f. Signature move: changing a rule reprints the arc lettering on the felt.

FINISH: unreviewed and undocumented is unfinished; this build ends with the finish review, the verdict, DESIGN.md, and every shipping raster carrying its provenance
