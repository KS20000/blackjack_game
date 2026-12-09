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
    fontFamily: "Cinzel, Trajan Pro, Times New Roman, serif"
    fontSize: "0.95rem"
    fontWeight: 700
    letterSpacing: "0.14em"
  body:
    fontFamily: "Atkinson Hyperlegible, system-ui, -apple-system, Segoe UI, sans-serif"
    fontSize: "1rem"
    fontWeight: 400
    lineHeight: 1.5
  body-strong:
    fontFamily: "Atkinson Hyperlegible, system-ui, -apple-system, Segoe UI, sans-serif"
    fontSize: "1rem"
    fontWeight: 700
    lineHeight: 1.5
  hint:
    fontFamily: "Atkinson Hyperlegible, system-ui, -apple-system, Segoe UI, sans-serif"
    fontSize: "0.85rem"
    fontWeight: 400
    lineHeight: 1.4
  money:
    fontFamily: "Atkinson Hyperlegible, system-ui, -apple-system, Segoe UI, sans-serif"
    fontSize: "1.25rem"
    fontWeight: 700
    fontFeature: "\"tnum\""
rounded:
  kbd: "4px"
  card: "6px"
  input: "8px"
  status: "10px"
  hand: "14px"
  panel: "16px"
  felt: "28px"
  pill: "999px"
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
    rounded: "{rounded.pill}"
    padding: "0.55rem 1.25rem"
    height: "2.75rem"
  button-primary-hover:
    backgroundColor: "{colors.gold-bright}"
    textColor: "{colors.ink}"
  button-table:
    backgroundColor: "transparent"
    textColor: "{colors.print}"
    typography: "{typography.body-strong}"
    rounded: "{rounded.pill}"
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
    rounded: "{rounded.pill}"
    padding: "0.4rem 0.8rem"
  nav-link-current:
    backgroundColor: "{colors.print}"
    textColor: "{colors.ink}"
    rounded: "{rounded.pill}"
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
    rounded: "{rounded.pill}"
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
    rounded: "{rounded.pill}"
    size: "3.4rem"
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
- Engraved roman capitals (Cinzel) for the felt and headings; Atkinson Hyperlegible for every control and sentence.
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
- **Loss Text Red** (#ff8f84): red text on the rail (form errors, red suits in the round log); 7.8:1 on rail-2.

### Neutral
- **Leather Rail** (#16110d): page background and number-input wells.
- **Rail Panel** (#211913): sheet, control bar, side rail, status box.
- **Rail Leather Edge** (#2e231a): the 14px padded border around the felt.
- **Stitch Line** (#45372a): every hairline divider and panel border on the rail.
- **Baize** (#0e5a3c): the felt, with a faint fractal-noise grain and a soft top light.
- **Deep Baize** (#09452e): the card back field.
- **Silkscreen Cream** (#efe3c2): primary text everywhere, felt lettering, open betting circles, current nav pill. 6.5:1 on baize.
- **Faded Print** (#cfc4a3): secondary lettering on the felt and secondary text on felt; 4.7:1 on baize.
- **Rail Secondary** (#b9ab8e): secondary text on the rail (hints, nav, log); 7.7:1 on rail-2.
- **Cardstock** (#fbfaf6): card faces and the card-back frame.
- **Ink** (#17130f): text on gold, cream and cardstock.

### Chip denominations
$1 bone (#ece7da, dark edge #6d6658), $5 red (#b3261e), $25 green (#1f7a4c), $100 black (#1a1a1a), $500 purple (#5b2a86), $1,000 amber (#c9861a), $5,000 brown (#7a5c38). Every chip carries a dashed white edge ring (#6d6658 on the $1 chip). These colours belong to chips only.

### Named Rules
**The Gold Is Yours Rule.** Gold marks your seat, the active hand, the primary action, a changed rule, or focus. Never use it as decoration or for a bot's seat.

**The Two Materials Rule.** Every surface is either rail (browns) or felt (green). New panels are rail; play happens on felt. No third surface colour.

**The Contrast On Felt Rule.** Text on baize is cream (#efe3c2) or faded print (#cfc4a3). Table Gold on baize measures only 4.05:1, so it is kept for linework and rings there; gold lettering on the felt uses Felt Gold (#e2c26c, 4.78:1).

## Typography

**Display Font:** Cinzel 500/700 (with Trajan Pro, Times New Roman, serif)
**Body Font:** Atkinson Hyperlegible 400/700 (with system-ui, sans-serif)

**Character:** Cinzel is the engraved roman of a casino's printed layout and appears only where a table would be lettered: the felt, the wordmark, headings. Atkinson Hyperlegible does all the work of reading and operating, chosen for unambiguous numerals and letterforms.

### Hierarchy
- **Felt print** (Cinzel 700, 34px in SVG units, 4px tracking, uppercase): the payout line on the felt arc.
- **Felt print 2** (Cinzel 500, 21px, 3px tracking, faded print): the dealer rule line.
- **Felt band** (Cinzel 700, 18px, 4px tracking, gold): the insurance band (see the contrast rule).
- **Felt small print** (Cinzel 500, 14px, 1.5px tracking): the condensed rule list; dropped on phones.
- **Headline** (Cinzel 700, 1.9rem, 0.04em): view titles such as "House rules".
- **Wordmark** (Cinzel 700, 1.35rem, 0.08em; 1.1rem on phones).
- **Section label** (Cinzel 700, 0.95rem, 0.14em, uppercase, gold): fieldset legends for rule chapters and rail section headings ("Rules in force", "This round"). These are real headings for real groups, never decorative kickers above another heading.
- **Body** (Atkinson 400, 1rem/1.5): sentences, prompts (1.1rem in the control bar), footer (0.875rem, max 70ch).
- **Body strong** (Atkinson 700, 1rem): field labels, buttons, hand totals.
- **Hint** (Atkinson 400, 0.85rem/1.4, max 60ch): rule explanations under each field.
- **Money** (Atkinson 700, tabular figures): bankroll (1.25rem), bet amounts, totals, log lines. Negative values use a true minus (−).

### Named Rules
**The Tabular Money Rule.** Every amount, total and count uses `font-variant-numeric: tabular-nums` so figures don't jitter as they change.

**The Engraving Is For Lettering Rule.** Cinzel never sets a sentence, a control, or a number the visitor must read precisely.

## Layout

Desktop first, single column on phones. The page is a three-row grid (top bar, main, footer) on the rail. Horizontal page padding is `clamp(1rem, 3vw, 2.5rem)`.

- **Lobby:** felt preview (1.8fr) beside the rules sheet (min 330px, 1fr); both sticky at 1.5rem. The sheet scrolls internally with its action row pinned at its foot.
- **Table:** felt plus control bar (1fr) beside a 19rem side rail. Seats sit along the felt's curve: outer seats are lifted by `--lift × 1.75rem`. The move buttons live in one fixed bar under the felt so hands can split and move without the controls moving.
- **≤1000px:** both views stack; panels stop being sticky; the sheet's action row becomes a sticky footer.
- **≤600px:** top bar wraps with the nav on its own row; the felt border thins to 8px; seats become a horizontally scrolling, snap-aligned strip with faded edges; the control bar sticks to the bottom of the viewport; cards shrink to 3.1rem; the felt crops to its centre and drops the small print.

Spacing steps through 0.25, 0.5, 0.75, 1, 1.25, 1.5, 2 and 2.5rem. Interactive targets are at least 2.75rem (inputs 2.5rem).

## Elevation & Depth

Depth is physical and sparse: the felt sits in a padded rail, cards and chips sit on the felt, and the active hand lifts off it. Panels on the rail are flat, separated by hairlines rather than shadows.

### Shadow Vocabulary
- **Felt well** (`inset 0 0 0 2px #a8883a, inset 0 10px 40px rgb(0 0 0 / 0.35), 0 12px 32px rgb(0 0 0 / 0.45)`): the felt only: gold inlay, recessed baize, rail lifted from the page.
- **Card** (`0 1px 1px rgb(0 0 0 / 0.25), 0 4px 10px rgb(0 0 0 / 0.3)`): playing cards.
- **Active hand** (`0 0 0 4px rgb(212 178 90 / 0.18), 0 8px 20px rgb(0 0 0 / 0.3)`): with the 2px gold border on the hand in play.
- **Primary button** (`0 2px 8px rgb(0 0 0 / 0.35)`).
- **Result tag** (`0 3px 10px rgb(0 0 0 / 0.45)`): win/lose/push tags laid over a hand.
- **Chip** (`0 1px 2px rgb(0 0 0 / 0.5)`; bet buttons `0 2px 6px rgb(0 0 0 / 0.45)`).
- **Sticky bar** (`0 -10px 24px…28px rgb(0 0 0 / 0.45…0.55)`): sticky sheet footer and phone control bar, casting upward.

### Named Rules
**The Flat Rail Rule.** Rail panels never cast shadows unless they stick over scrolling content. Depth belongs to objects on the felt.

## Shapes

Soft, physical shapes. The felt is a table outline: squared shoulders at the dealer side and a deep elliptical belly at the player side (`28px 28px 50% 50% / 28px 28px 34% 34%`; `20px 20px 40% 40% / 20px 20px 18% 18%` on phones). Buttons, nav links, segmented controls, switches, chips and betting circles are fully round (999px / 50%). Panels use 16px corners, hands 14px, inputs 8px, cards and result tags 6px, key hints 4px. Borders are 1px hairlines on the rail and 1.5px on controls; betting circles use a 2.5px cream ring (3.5px gold for yours, dashed at 35% for an open seat). Cards are 5:7.

## Components

### Buttons
- **Shape:** pill (999px), min height 2.75rem, padding 0.55rem 1.25rem, 700 weight.
- **Primary:** gold on ink with a soft drop; hover to Bright Gold. One per decision point (Take a seat, Deal, Run simulation, the default move).
- **Table:** transparent, cream text, Faded Print 1.5px border; hover fills cream at 10% and the border goes full cream. Used for the other legal moves.
- **Quiet:** underlined Rail Secondary text with no border (Reset to standard, Leave the table, Clear).
- **States:** press nudges down 1px; disabled at 45% opacity; focus is the global 3px gold outline at 2px offset. Move buttons carry a `kbd` key hint (H, S, D, P, R, Enter) hidden on touch devices.
- **Chip buttons:** 3.4rem (3rem on phones) round chips in their denomination colour with a 4px dashed white edge; hover lifts 2px.

### Inputs / Fields
- **Number input:** rail-coloured well, 1.5px Stitch Line border, 8px corners, right-aligned tabular figures; hover border to Rail Secondary; invalid border to Chip Red; gold caret.
- **Switch:** 2.75 × 1.6rem pill; off is a rail well with a Rail Secondary knob; on fills gold with an ink knob.
- **Segmented choice:** pill track on the rail well; the checked option is a cream pill with ink text.
- **Field row:** label and control on one line, hint beneath, hairline between rows. A rule changed from the standard gets a small gold dot before its label.

### Navigation
Top bar with the Cinzel wordmark, then pill links in Rail Secondary; hover lifts to a rail-2 fill; the current page is a cream pill with ink text. The bankroll sits at the far right in tabular cream figures, shown only while a game runs.

### Cards / Containers
- **Panel** (sheet, control bar, side rail): Rail Panel fill, 1px Stitch Line border, 16px corners, 1.25–1.5rem padding, flat.
- **Status box:** the same, 10px corners; error variant switches border to Chip Red and text to Loss Text Red.

### Signature: the printed layout
An inline SVG draws concentric arcs sharing a centre above the felt: payout, dealer rule, gold insurance band between two gold rule lines, and two lines of small print. The lobby uses deep arcs plus betting circles; the table uses flatter arcs so the lettering stays large without pushing the cards down. When a rule changes, only the lines whose text changed replay the `reprint` animation (600ms: blur and fade in, flash to #fff8e4, settle).

### Playing cards and chips
Cards are 4rem wide (3.1rem on phones) cardstock with rank and drawn suit in opposite corners, a large centre suit, and Cinzel letters for court cards; overlapped by −1.6rem. Red suits use Chip Red. The back is Deep Baize with a gold diamond lattice inside a 4px cardstock frame. New cards deal in from the upper right (260ms, 60ms stagger). Bets are stacks of up to three 1.3rem chips on a betting circle. Results appear as small tags over the hand: gold "Win", Chip Red "Lose", cream "Push", each with the reason on a second line.

### Motion
One easing, `cubic-bezier(0.16, 1, 0.3, 1)`. State transitions 160–200ms, press 120ms, deal 260ms, reprint 600ms. Reduced motion collapses all of it to 1ms.

## Do's and Don'ts

### Do:
- **Do** print any rule that changes play onto the felt and re-ink only the lines that changed.
- **Do** keep the move buttons in one fixed bar under the felt, with keyboard hints.
- **Do** use gold for exactly one meaning: yours or active.
- **Do** set every amount in tabular figures with a true minus sign.
- **Do** draw suits as the shared SVG symbols and give every card a spoken name ("Ace of spades").
- **Do** keep felt text cream or faded print; reserve gold lettering on felt for large sizes.
- **Do** say plainly that this is a simulator with no real money.

### Don't:
- **Don't** hide the rules in force behind a settings menu or modal.
- **Don't** use emoji or font glyphs for suits; use the drawn symbols.
- **Don't** introduce a third surface colour or a gradient background behind the interface.
- **Don't** use chip colours for anything but chips.
- **Don't** set sentences, controls or numbers in Cinzel.
- **Don't** add shadows to flat rail panels unless they stick over scrolling content.
- **Don't** show deposits, odds offers, or anything that reads as real-money gambling.
