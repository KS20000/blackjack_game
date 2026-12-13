---
name: Custom Blackjack
description: Play blackjack under rules you set, printed on the felt in front of you; a simulator, never real money.
colors:
  rail: "#16110d"
  rail-2: "#211913"
  rail-3: "#2e231a"
  rail-line: "#45372a"
  felt: "#0e5a3c"
  felt-deep: "#09452e"
  print: "#efe3c2"
  print-2: "#cfc4a3"
  text-2: "#b9ab8e"
  gold: "#d4b25a"
  gold-print: "#e2c26c"
  gold-bright: "#e2c26c"
  gold-deep: "#a8883a"
  chip-red: "#b3261e"
  red-text: "#ff8f84"
  cardstock: "#fbfaf6"
  ink: "#17130f"
  chip-1: "#ece7da"
  chip-5: "#b3261e"
  chip-25: "#1f7a4c"
  chip-100: "#1a1a1a"
  chip-500: "#5b2a86"
  chip-1000: "#c9861a"
  chip-5000: "#7a5c38"
  series-flat: "#338ced"
  series-spread: "#00a888"
  series-half-kelly: "#9887ef"
  series-full-kelly: "#e24d8b"
typography:
  felt-print:
    fontFamily: "Cinzel, Trajan Pro, Times New Roman, serif"
    fontSize: "34px"
    fontWeight: 700
    letterSpacing: "4px"
  felt-print-2:
    fontFamily: "Cinzel, Trajan Pro, Times New Roman, serif"
    fontSize: "21px"
    fontWeight: 500
    letterSpacing: "3px"
  felt-small-print:
    fontFamily: "Cinzel, Trajan Pro, Times New Roman, serif"
    fontSize: "14px"
    fontWeight: 500
    letterSpacing: "1.5px"
  headline:
    fontFamily: "Cinzel, Trajan Pro, Times New Roman, serif"
    fontSize: "1.9rem"
    fontWeight: 700
    letterSpacing: "0.04em"
  wordmark:
    fontFamily: "Cinzel, Trajan Pro, Times New Roman, serif"
    fontSize: "1.35rem"
    fontWeight: 700
    letterSpacing: "0.08em"
  section-label:
    fontFamily: "Libre Franklin, system-ui, -apple-system, Segoe UI, sans-serif"
    fontSize: "1.1rem"
    fontWeight: 700
    letterSpacing: "0"
  body:
    fontFamily: "Libre Franklin, system-ui, -apple-system, Segoe UI, sans-serif"
    fontSize: "1rem"
    fontWeight: 400
    lineHeight: 1.5
  body-strong:
    fontFamily: "Libre Franklin, system-ui, -apple-system, Segoe UI, sans-serif"
    fontSize: "1rem"
    fontWeight: 700
    lineHeight: 1.5
  hint:
    fontFamily: "Libre Franklin, system-ui, -apple-system, Segoe UI, sans-serif"
    fontSize: "0.85rem"
    fontWeight: 400
    lineHeight: 1.4
  money:
    fontFamily: "Libre Franklin, system-ui, -apple-system, Segoe UI, sans-serif"
    fontSize: "1.25rem"
    fontWeight: 700
    fontFeature: "\"tnum\""
  figure:
    fontFamily: "Libre Franklin, system-ui, -apple-system, Segoe UI, sans-serif"
    fontSize: "1.75rem"
    fontWeight: 700
    lineHeight: 1.15
    fontFeature: "\"tnum\""
  chart-label:
    fontFamily: "Libre Franklin, system-ui, -apple-system, Segoe UI, sans-serif"
    fontSize: "12px"
    fontWeight: 700
    fontFeature: "\"tnum\""
rounded:
  kbd: "4px"
  card: "6px"
  input: "8px"
  status: "10px"
  popover: "12px"
  hand: "14px"
  panel: "16px"
  felt-run: "24px"
  felt: "28px"
  control: "6px"
spacing:
  xxs: "0.25rem"
  xs: "0.5rem"
  sm: "0.75rem"
  md: "1rem"
  lg: "1.25rem"
  xl: "1.5rem"
  2xl: "2rem"
  3xl: "2.5rem"
components:
  button-primary:
    backgroundColor: "{colors.gold}"
    textColor: "{colors.ink}"
    typography: "{typography.body-strong}"
    rounded: "{rounded.control}"
    padding: "0.55rem 1.25rem"
    height: "2.75rem"
  button-primary-hover:
    backgroundColor: "{colors.gold-bright}"
    textColor: "{colors.ink}"
  button-table:
    backgroundColor: "transparent"
    textColor: "{colors.print}"
    typography: "{typography.body-strong}"
    rounded: "{rounded.control}"
    padding: "0.55rem 1.25rem"
    height: "2.75rem"
  button-quiet:
    backgroundColor: "transparent"
    textColor: "{colors.text-2}"
    typography: "{typography.body-strong}"
    padding: "0.55rem 0.75rem"
    height: "2.75rem"
  nav-link:
    backgroundColor: "transparent"
    textColor: "{colors.text-2}"
    rounded: "{rounded.control}"
    padding: "0.4rem 0.8rem"
  nav-link-current:
    backgroundColor: "{colors.print}"
    textColor: "{colors.ink}"
    rounded: "{rounded.control}"
    padding: "0.4rem 0.8rem"
  input-number:
    backgroundColor: "{colors.rail}"
    textColor: "{colors.print}"
    rounded: "{rounded.input}"
    padding: "0.45rem 0.6rem"
    height: "2.5rem"
  segmented-option-checked:
    backgroundColor: "{colors.print}"
    textColor: "{colors.ink}"
    rounded: "{rounded.control}"
    padding: "0.3rem 0.8rem"
  panel:
    backgroundColor: "{colors.rail-2}"
    textColor: "{colors.print}"
    rounded: "{rounded.panel}"
    padding: "1.25rem"
  playing-card:
    backgroundColor: "{colors.cardstock}"
    textColor: "{colors.ink}"
    rounded: "{rounded.card}"
    width: "4rem"
  result-win:
    backgroundColor: "{colors.gold}"
    textColor: "{colors.ink}"
    rounded: "{rounded.card}"
    padding: "0.25rem 0.6rem"
  result-lose:
    backgroundColor: "{colors.chip-red}"
    textColor: "#fff4ef"
    rounded: "{rounded.card}"
    padding: "0.25rem 0.6rem"
  result-push:
    backgroundColor: "{colors.print}"
    textColor: "{colors.ink}"
    rounded: "{rounded.card}"
    padding: "0.25rem 0.6rem"
  chip-button:
    rounded: "{rounded.control}"
    size: "3.4rem"
  rule-chip:
    backgroundColor: "transparent"
    textColor: "{colors.text-2}"
    rounded: "{rounded.control}"
    padding: "0.15rem 0.7rem"
  rule-chip-changed:
    backgroundColor: "transparent"
    textColor: "{colors.print}"
    rounded: "{rounded.control}"
    padding: "0.15rem 0.7rem"
  popover:
    backgroundColor: "{colors.rail-3}"
    textColor: "{colors.print}"
    rounded: "{rounded.popover}"
    padding: "1rem"
    width: "16rem"
  progress-track:
    backgroundColor: "{colors.rail-2}"
    rounded: "{rounded.control}"
    height: "0.5rem"
  progress-fill:
    backgroundColor: "{colors.gold}"
    rounded: "{rounded.control}"
    height: "0.5rem"
  run-column:
    backgroundColor: "{colors.felt}"
    textColor: "{colors.print}"
    rounded: "{rounded.felt-run}"
    padding: "1.1rem 1.4rem 1rem"
  run-figure:
    textColor: "{colors.print}"
    typography: "{typography.figure}"
  run-figure-broke:
    textColor: "{colors.red-text}"
    typography: "{typography.figure}"
  sim-panel:
    backgroundColor: "{colors.rail-2}"
    textColor: "{colors.text-2}"
    rounded: "{rounded.panel}"
    padding: "1.25rem 1.4rem"
  chart-tip:
    backgroundColor: "{colors.rail}"
    textColor: "{colors.print}"
    rounded: "{rounded.input}"
    padding: "0.4rem 0.6rem"
---

# Design System: Custom Blackjack

## Overview

**Creative North Star: "Printed Felt"**

The site is a casino table seen from the player's chair. A dark leather rail surrounds a field of deep baize; the house rules are silkscreened onto the felt in cream roman capitals along concentric arcs, exactly where a real table prints "Blackjack pays 3 to 2". Because this is a simulator where the visitor sets the rules, the printing is live: change a rule on the sheet and only the affected line of lettering re-inks on the felt. The rules in force are never hidden in a settings drawer; they are on the table at all times.

Everything off the felt is rail: warm near-black panels with hairline borders, where the interface lives in a plain, highly legible sans. Gold is reserved for what is yours or what is active (your seat, the hand in play, the primary action, a changed rule, focus). Chip red marks losses. Cards are white stock with drawn SVG suits; bets are stacks of denomination-coloured chips. The density is that of a working table, not a showroom: one stable control bar under the felt for fast, repeated play, and a side rail that keeps the rules and the round log in view.

The system rejects the generic centred card-game app with a gradient background, emoji suits, and rules buried behind a cog.

**Key Characteristics:**
- Two materials only: the leather rail (interface) and the baize felt (play surface).
- Rules printed on the felt as arc lettering, re-inked line by line when they change.
- Engraved roman capitals (Cinzel) for the felt and headings; Libre Franklin for every control and sentence.
- Gold means "yours or active"; chip red means "lost"; nothing else gets an accent.
- Money always in tabular figures.

## Colors

A warm, low-key palette: leather browns and baize green carry the surface, silkscreen cream carries the text, and two accents (gold, chip red) carry meaning.

### Primary
- **Table Gold** (#d4b25a): the active hand's ring, your betting circle and seat label, the primary button, the changed-rule dot, chapter and rail headings, focus outlines, text selection, and the rule lines on the felt. **Felt Gold** (#e2c26c) letters the insurance band: 4.78:1 on baize. 8.5:1 on the rail panel.
- **Bright Gold** (#e2c26c): primary button hover only.
- **Rail Gold** (#a8883a): the thin inlaid line where rail meets felt (inset 2px), and nothing else.

### Secondary
- **Chip Red** (#b3261e): loss tags, error borders, red suits on cards, the $5 chip.
- **Loss Text Red** (#ff8f84): red text on the rail (form errors, red suits in the round log); 7.8:1 on rail-2. On the felt it sets only the large bold "Went broke" figure of a simulator run (3.7:1, large text only).

### Neutral
- **Leather Rail** (#16110d): page background and number-input wells.
- **Rail Panel** (#211913): sheet, control bar, side rail, status box.
- **Rail Leather Edge** (#2e231a): the 14px padded border around the felt.
- **Stitch Line** (#45372a): every hairline divider and panel border on the rail.
- **Baize** (#0e5a3c): the felt, with a faint fractal-noise grain and a soft top light.
- **Deep Baize** (#09452e): the card back field.
- **Silkscreen Cream** (#efe3c2): primary text everywhere, felt lettering, open betting circles, current nav link. 6.5:1 on baize.
- **Faded Print** (#cfc4a3): secondary lettering on the felt and secondary text on felt; 4.7:1 on baize.
- **Rail Secondary** (#b9ab8e): secondary text on the rail (hints, nav, log); 7.7:1 on rail-2.
- **Cardstock** (#fbfaf6): card faces and the card-back frame.
- **Ink** (#17130f): text on gold, cream and cardstock.

### Chip denominations
$1 bone (#ece7da, dark edge #6d6658), $5 red (#b3261e), $25 green (#1f7a4c), $100 black (#1a1a1a), $500 purple (#5b2a86), $1,000 amber (#c9861a), $5,000 brown (#7a5c38). Every chip has six cream edge spots (#f6f1e4; #6d6658 on the $1 chip) around a moulded ring. These colours belong to chips only.

### Data series
The simulator compares four ways to size a bet, always in this order and always in these colours: **Flat bet blue** (#338ced), **Count spread aqua** (#00a888), **Half Kelly violet** (#9887ef), **Full Kelly magenta** (#e24d8b). They share one lightness band, were chosen to stay apart under colour-blindness, and leave out gold and red, which on this page mean the typical session and losses. On the Rail Panel they measure 4.7 to 5.8:1; on baize they fall to 2.2 to 2.8:1, so they live on rail panels only.

Every other chart mark is drawn from the existing palette. On felt: the 90% band is Silkscreen Cream at 10% fill, single sample sessions are cream hairlines (1.25px at 28%), the starting bankroll is a dashed cream line, and the typical (median) session is a 3px Table Gold line with its label in Felt Gold. On the rail: histogram bars are cream at 70%, the bar holding the sessions that went broke is Chip Red, the start line is dashed Rail Secondary, this run's median is a solid gold rule and the last run's median a dashed gold rule. Gridlines are the text colour at 12%; axis figures are the text colour at 80%.

### Named Rules
**The Gold Is Yours Rule.** Gold marks your seat, the active hand, the primary action, a changed rule, or focus. Never use it as decoration or for a bot's seat.

**The Two Materials Rule.** Every surface is either rail (browns) or felt (green). New panels are rail; play happens on felt. No third surface colour.

**The Contrast On Felt Rule.** Text on baize is cream (#efe3c2) or faded print (#cfc4a3). Table Gold on baize measures only 4.05:1, so it is kept for linework and rings there; gold lettering on the felt uses Felt Gold (#e2c26c, 4.78:1).

**The Series Stay On The Rail Rule.** The four bet-sizing colours appear only on rail panels and only for the four bet-sizing methods, in fixed order. They never go on the felt, where none of them reaches 3:1.

**The Gold Median Rule.** On a chart, gold is the typical (median) session, the money you are most likely to end with: solid for this run, dashed for the last run. Every other mark is cream, Rail Secondary, a series colour, or red for sessions that went broke.

## Typography

**Display Font:** Cinzel 500/700 (with Trajan Pro, Times New Roman, serif)
**Body Font:** Libre Franklin 400/700 (with system-ui, sans-serif)

**Character:** Cinzel is the engraved roman of a casino's printed layout and appears only where a table would be lettered: the felt, the wordmark, page titles. Libre Franklin does all the work of reading and operating; its zeros have no slash, so money reads as money.

### Hierarchy
- **Felt print** (Cinzel 700, 34px in SVG units, 4px tracking, uppercase): the payout line on the felt arc.
- **Felt print 2** (Cinzel 500, 21px, 3px tracking, faded print): the dealer rule line.
- **Felt band** (Cinzel 700, 18px, 4px tracking, gold): the insurance band (see the contrast rule).
- **Felt small print** (Cinzel 500, 14px, 1.5px tracking): the condensed rule list; dropped on phones.
- **Headline** (Cinzel 700, 1.9rem, 0.04em): view titles such as "House rules".
- **Wordmark** (Cinzel 700, 1.35rem, 0.08em; 1.1rem on phones).
- **Section label** (Libre Franklin 700, 1.1–1.15rem, sentence case, cream): fieldset legends for rule chapters, simulator panels and the headings beside the table ("Also at this table", "This round"). These are real headings for real groups, never decorative kickers above another heading.
- **Body** (Libre Franklin 400, 1rem/1.5): sentences, prompts (1.1rem in the control bar), footer (0.875rem, max 70ch).
- **Body strong** (Libre Franklin 700, 1rem): field labels, buttons, hand totals.
- **Hint** (Libre Franklin 400, 0.85rem/1.4, max 60ch): rule explanations under each field.
- **Money** (Libre Franklin 700, tabular figures): bankroll (1.25rem), bet amounts, totals, log lines. Negative values use a true minus (−).
- **Figure** (Libre Franklin 700, 1.75rem/1.15, tabular; 1.45rem on phones): the four headline figures of a simulator run. Its term sits above in 0.85rem faded print; its ± range and its change since the last run sit below in 0.85rem.
- **Chart label** (Libre Franklin 700, 12px, tabular): direct labels on chart lines ("typical $1,080", "start $1,000"), haloed in the surface colour so they read over the lines. Axis figures use the same size at regular weight.
- **Simulator headings:** run column titles are the section label at 1.05rem on the felt (cream; Felt Gold for This run); a panel's one-sentence answer is body at 1.1rem in full cream above the explanation in Rail Secondary.

### Named Rules
**The Tabular Money Rule.** Every amount, total and count uses `font-variant-numeric: tabular-nums` so figures don't jitter as they change.

**The Engraving Is For Lettering Rule.** Cinzel never sets a sentence, a control, or a number the visitor must read precisely.

**The Show The Noise Rule.** A house edge, an expected result or a counting gain is never printed without its 95% range (as "±" or "give or take"), and a change in the house edge between two runs is labelled real or noise.

## Layout

Desktop first, single column on phones. The page is a three-row grid (top bar, main, footer) on the rail. Horizontal page padding is `clamp(1rem, 3vw, 2.5rem)`.

- **Play (home):** the same felt (1.8fr) beside the headline, one large gold Play now and the table in force; a ruled two-column "How it works" below. On phones the headline and button come first.
- **Rules:** felt preview (1.8fr) beside the rules sheet (min 330px, 1fr); both sticky at 1.5rem. The sheet scrolls internally with its action row pinned at its foot.
- **Table:** the felt (1fr) beside a 16.5rem side rail. Seats sit along the felt's curve: outer seats are lifted by `--lift × 1.75rem`. The chips and the moves sit at the foot of the felt, in the same place, and every seat keeps room for its cards before the deal, so nothing jumps between betting and playing. While you bet, your circle is live: chips land in it as a pile with the total beside it, and a click takes the last one back. On phones the controls are a bar under the felt instead.
- **Simulator:** one column with 1.25rem gaps. The run bar spans the width (size control, size note, Exact size, Run button; rule chips on a second row under a hairline). Below the headline sentence, two equal felt columns, Previous run and This run, share subgrid rows so their titles, figures and charts line up. With no previous run, This run takes 2fr and a dashed placeholder takes 1fr. Under the runs, rail panels sit two to a row; the counting and bet-sizing panels span both.
- **≤1000px:** both views stack; panels stop being sticky; the sheet's action row becomes a sticky footer. In the simulator, run columns and panels stack with This run first, and the Run button takes its own full-width row.
- **≤600px:** top bar wraps with the nav on its own row; the felt border thins to 8px; seats become a horizontally scrolling, snap-aligned strip with faded edges; the control bar sticks to the bottom of the viewport; cards shrink to 3.1rem; the felt crops to its centre and drops the small print. Simulator run figures go two by two, the size note takes its own row, and the bet-sizing charts stack.

Spacing steps through 0.25, 0.5, 0.75, 1, 1.25, 1.5, 2 and 2.5rem. Interactive targets are at least 2.75rem (inputs 2.5rem).

## Elevation & Depth

Depth is physical and sparse: the felt sits in a padded rail, cards and chips sit on the felt, and the active hand lifts off it. Panels on the rail are flat, separated by hairlines rather than shadows.

### Shadow Vocabulary
- **Felt well** (`inset 0 0 0 2px #a8883a, inset 0 10px 40px rgb(0 0 0 / 0.35), 0 12px 32px rgb(0 0 0 / 0.45)`): the felt only: gold inlay, recessed baize, rail lifted from the page.
- **Card** (`0 1px 1px rgb(0 0 0 / 0.25), 0 4px 10px rgb(0 0 0 / 0.3)`): playing cards.
- **Active hand:** no shadow; a 2px gold border and a slightly darker felt mark the hand in play.
- **Primary button** (`0 2px 8px rgb(0 0 0 / 0.35)`).
- **Result tag** (`0 3px 10px rgb(0 0 0 / 0.45)`): win/lose/push tags laid over a hand.
- **Chip** (`0 1px 2px rgb(0 0 0 / 0.5)`; bet buttons `0 2px 6px rgb(0 0 0 / 0.45)`).
- **Sticky bar** (`0 -10px 24px…28px rgb(0 0 0 / 0.45…0.55)`): sticky sheet footer and phone control bar, casting upward.
- **Popover** (`0 12px 28px rgb(0 0 0 / 0.5)`): the Exact size fields, which float over the page.
- **Chart tip** (`0 6px 18px rgb(0 0 0 / 0.5)`): the hover tooltip on charts.

Simulator run columns are pieces of felt and carry the felt well. Popovers and tooltips float over content, so like sticky bars they may cast a shadow; panels at rest stay flat.

### Named Rules
**The Flat Rail Rule.** Rail panels never cast shadows unless they stick over scrolling content. Depth belongs to objects on the felt.

## Shapes

Soft, physical shapes. The felt is a table outline: squared shoulders at the dealer side and a deep elliptical belly at the player side (`28px 28px 50% 50% / 28px 28px 34% 34%`; `20px 20px 40% 40% / 20px 20px 18% 18%` on phones). The table in play is longer, so its curve has a fixed depth of 9rem (4.5rem at 1000px or narrower) to keep the chips inside it. Only switches, chips and betting circles are round. Buttons use 6px corners, segmented controls 7px, panels 10px, hands and inputs 8px, cards 6px, result tags and rule tags 4px. Borders are 1px hairlines on the rail and 1.5px on controls; betting circles use a 2.5px cream ring (3.5px gold for yours, dashed at 35% for an open seat). Cards are 5:7.

Simulator run columns are felt cut as a slab rather than a table: a 10px leather border and plain 24px corners (8px and 18px on phones), no belly. The empty Previous run slot is the same 24px shape drawn as a 1.5px dashed Stitch Line outline. Popovers use 12px corners; histogram bars have 4px top corners.

## Components

### Buttons
- **Shape:** 6px corners, min height 2.75rem, padding 0.55rem 1.25rem, 700 weight.
- **Primary:** flat gold on ink; hover to Bright Gold. One per decision point (Play now, Deal, never a move such as Stand: the table does not coach; Run simulation).
- **Table:** transparent, cream text, Faded Print 1.5px border; hover fills cream at 10% and the border goes full cream. Used for the other legal moves.
- **Quiet:** underlined Rail Secondary text with no border (Reset to standard, Leave the table, Clear).
- **States:** press nudges down 1px; disabled at 45% opacity; focus is the global 3px gold outline at 2px offset. Move buttons carry a `kbd` key hint (H, S, D, P, R, Enter) hidden on touch devices.
- **Chip buttons:** 3.4rem (3rem on phones) round chips in their denomination colour with cream edge spots and the plain value in the middle; hover lifts 2px.

### Inputs / Fields
- **Number input:** rail-coloured well, 1.5px Stitch Line border, 8px corners, right-aligned tabular figures; hover border to Rail Secondary; invalid border to Chip Red; gold caret.
- **Switch:** 2.75 × 1.6rem pill; off is a rail well with a Rail Secondary knob; on fills gold with an ink knob.
- **Segmented choice:** a 7px-cornered track on the rail well; the checked option is a cream block with ink text.
- **Field row:** label and control on one line, hint beneath, hairline between rows. A rule changed from the standard gets a small gold dot before its label.

### Navigation
Top bar with the Cinzel wordmark, then plain links in Rail Secondary; the current page is cream with a 2px gold underline. The bankroll sits at the far right in tabular cream figures, shown only while a game runs.

### Cards / Containers
- **Panel** (rules sheet, simulator panels): Rail Panel fill, no border, 10px corners, (the moves and the notes beside the table sit straight on the rail, with no box) 1.25–1.5rem padding, flat.
- **Status box:** the same, 10px corners; error variant switches border to Chip Red and text to Loss Text Red.

### Signature: the printed layout
An inline SVG draws concentric arcs sharing a centre above the felt: payout, dealer rule, gold insurance band between two gold rule lines, and two lines of small print. The lobby uses deep arcs plus betting circles; the table uses flatter arcs so the lettering stays large without pushing the cards down. When a rule changes, only the lines whose text changed replay the `reprint` animation (600ms: blur and fade in, flash to #fff8e4, settle).
On the Play page the seats can be moved: your circle and the bots' show a grab cursor, the one being dragged follows the pointer while its old place fades to 35%, and the spot it would land on fills with gold. The **Bots** counter beside Play now is two 2.75rem square buttons with a 1.5px Rail line around the number. At the table itself, seats nobody took stay as faint dashed, numbered circles; they shrink when the others need room and are left out below 1001px.

**Big monitors.** Above 1440px the table grows by `--grow` (1 to 1.75, set in `table.js` from the window's width and height). Cards, chips, circles and seat labels take all of it, the buttons 60% and the side panel 40%, while the lettering stops near 62rem and only reaches about 80rem at full size: it is print on the table, not a headline. The felt fills the window's height and the seats follow the curve edge to edge. Laptops, tablets and phones are untouched.

### Playing cards and chips
Cards are 4rem wide (3.1rem on phones) cardstock with rank and drawn suit in opposite corners, a large centre suit, and Cinzel letters for court cards; overlapped by −1.6rem. Red suits use Chip Red. The back is Deep Baize with a gold diamond lattice inside a 4px cardstock frame. New cards deal in from the upper right (260ms, 60ms stagger). Bets are stacks of up to three 1.4rem chips on a betting circle. Results appear as one-line tags across the foot of the cards, below the ranks: gold "Win", Chip Red "Lose", cream "Push"; the reason is there for screen readers.

### Run bar
The simulator's one control strip: a Rail Panel with 10px corners and no border. A segmented size control (Quick, Standard, Deep) in the segmented-choice style at 0.95rem, then a tabular note in Rail Secondary giving the size and its time, then an underlined Exact size disclosure that opens a Rail Leather Edge popover with two number fields, then the gold Run simulation button (min 11rem). Under a hairline, the rules in force run as chips: 1px Stitch Line pills in Rail Secondary at 0.85rem; a rule changed since the last run gets a gold border, cream text and a small gold dot before it (with a spoken "Changed since the last run"). An Edit rules link sits at the end of the row.

### Progress
A 0.5rem pill track in Rail Panel with a Stitch Line border, filled left to right in Table Gold as the run proceeds. Beneath it, a status line in Rail Secondary names the step being run, then the time taken; errors use Loss Text Red.

### Signature: run columns
Each run is a piece of felt titled Previous run or This run, with a sub-line of what changed (or the run size) in faded print. Four figures follow in a row: House edge, Typical ending, Finished ahead, Went broke. Each is a large tabular figure in cream, with its ± range in faded print beneath and, on This run, its change since the last run in bold cream; an edge change within the noise drops to regular faded print and says "noise". Went broke turns Loss Text Red once it reaches 1% (rounded). The bankroll fan chart fills the foot of the column, on a y-axis shared by both columns.

### Charts
- **Fan chart** (on felt): band, sample sessions, dashed start line and gold median as set out under Colors, with direct labels for the start and the typical ending and a key of short swatches beneath.
- **Histogram** (on a rail panel): where sessions ended, with labelled start, typical and last-run rules above the bars.
- **Bet-sizing lines** (on a rail panel): two side-by-side panels (a typical session, an unlucky one), four 2px series lines each, a legend of series swatches above, and end values set at the right edge.
- **Every chart:** a hover crosshair with a rail tooltip (first line in Rail Secondary, then values), a spoken summary of what it shows, and the same numbers in a figure set or table nearby.

### Sim panels and tables
- **Sim panel:** the Rail Panel with a gold section-label heading, a one-sentence answer in 1.1rem cream first, then the explanation in Rail Secondary (max 80ch).
- **Sim table:** full width, tabular figures, 1px Stitch Line rule under each row; row labels left-aligned in Rail Secondary, values right-aligned in cream, column heads bold cream.

### Motion
One easing, `cubic-bezier(0.16, 1, 0.3, 1)`. State transitions 160–200ms, press 120ms, deal 260ms, progress fill 250ms, reprint 600ms. Reduced motion collapses all of it to 1ms.

## Do's and Don'ts

### Do:
- **Do** print any rule that changes play onto the felt and re-ink only the lines that changed.
- **Do** keep the move buttons in one fixed bar under the felt, with keyboard hints.
- **Do** use gold for exactly one meaning: yours or active.
- **Do** set every amount in tabular figures with a true minus sign.
- **Do** draw suits as the shared SVG symbols and give every card a spoken name ("Ace of spades").
- **Do** keep felt text cream or faded print; reserve gold lettering on felt for large sizes.
- **Do** say plainly that this is a simulator with no real money.
- **Do** show each simulator run beside the previous one and open every section with a one-sentence answer.
- **Do** print every house edge, expected result and counting gain with its 95% range, and label an edge change real or noise.
- **Do** give every chart a hover crosshair and tooltip, a spoken summary, and the same numbers in a table or figure set.

### Don't:
- **Don't** hide the rules in force behind a settings menu or modal.
- **Don't** use emoji or font glyphs for suits; use the drawn symbols.
- **Don't** introduce a third surface colour or a gradient background behind the interface.
- **Don't** use chip colours for anything but chips.
- **Don't** set sentences, controls or numbers in Cinzel.
- **Don't** add shadows to flat rail panels unless they stick over scrolling content.
- **Don't** show deposits, odds offers, or anything that reads as real-money gambling.
- **Don't** put the bet-sizing series colours on the felt or use them for anything but the four bet-sizing methods.
