# How to play

The full guide to the game. Back to the [README](../README.md).

**Contents:** [Your moves](#your-moves) - [Commands](#commands) - [What a round looks like](#what-a-round-looks-like) - [Rules and seats](#rules-and-seats)

## Your moves

At each decision only the legal moves are offered. Type the letter in brackets.

| Key | Move | What it means |
|---|---|---|
| `h` | **H**it | Take another card |
| `s` | **S**tand | Keep your hand as it is |
| `d` | **D**ouble | Double your bet, take exactly one more card, then stand |
| `p` | s**P**lit | Two cards of the same rank become two hands, each with its own bet |
| `r` | su**R**render | Give up the hand and lose only half your bet (first decision only) |

Get closer to 21 than the dealer without going over. Cards 2-10 count face value, J/Q/K count 10, an Ace counts 1 or 11. A
two-card 21 is a **blackjack** and pays 3:2 by default. Not sure what to do? Type `/chart` for the basic-strategy chart.

## Commands

They work at any prompt.

| Command | What it does |
|---|---|
| `/start` | Start a game (from the lobby) |
| `/end` | End the current game and return to the lobby |
| `/set <rule> <value>` | Change a rule (**between games only** - end the game first) |
| `/rules <name>` | Switch to ready-made rules: `singapore` (the default), `american` or `european` |
| `/rules` | Re-read the current rules |
| `/?` | List every rule you can change, with options and current value |
| `/chart` | Basic-strategy chart for your current rules |
| `/montecarlo [hands] [pool]` | Simulate what could happen to your money (lobby only) - see [Monte Carlo](monte-carlo.md) |
| `/montecarlo seats` | Check whether any seat at the table is luckier (lobby only) |
| `/quit` | Exit |

## What a round looks like

You bet, the cards are dealt, you choose what to do with each hand, the AI players and dealer play, and everything is settled.
(What you type is shown after each prompt. This example uses `/set bots 2`, `/set dealer_peeks on` and `/set surrender late`;
on the default table there are no bots, and the dealer takes the second card only after everyone has played.)

```
  Place your bet ($10-$500): 10

--------------------------------------------------------------
  ROUND 1   |   Bankroll $1000.00
--------------------------------------------------------------

  Dealer : J♣ [??]

  You    : 4♠ 9♥ (13)                 bet $10
  Bot 1  : 10♠ 4♠ (14)                bet $10
  Bot 2  : Q♦ 6♦ (16)                 bet $30

  Dealer peeks for blackjack...
  No blackjack.

  You: 4♠ 9♥ (13)
  Your move  [H]it  [S]tand  [D]ouble  su[R]render: h
  => 4♠ 9♥ 6♦ (19)
  You: 4♠ 9♥ 6♦ (19)
  Your move  [H]it  [S]tand: s
  Bot 1 hits -> 10♠ 4♠ K♣ (24)
  Bot 1 busts with 10♠ 4♠ K♣ (24)

  Bot 2 surrenders.

  Dealer reveals: J♣ 5♦ (15)
  Dealer draws A♣ -> J♣ 5♦ A♣ (16)
  Dealer draws K♥ -> J♣ 5♦ A♣ K♥ (26)

  RESULTS
  -------
  You    hand 1: 4♠ 9♥ 6♦ (19)                WIN  +10.00
  Bot 1  hand 1: 10♠ 4♠ K♣ (24)               LOSE -10.00
  Bot 2  hand 1: Q♦ 6♦ (16)                   LOSE -15.00

  Bankroll: $1010.00
```

## Rules and seats

The table has `table_seats` betting spots. AI players (`bots`) and **your** hands (`hands`) share them, so
`bots + hands <= table_seats`. Choose your seat with `/set your_seat 1` (seat 1 plays first). Bots sit next to you unless
you say otherwise: `/set bot_seats 1,3,6` puts them in those seats, and `/set bot_seats auto` brings them back. On the website's Play page, click
a seat to sit there and drag the bots where you want them (or use the arrow keys). The bots play basic strategy beside you and their results never touch your bankroll. To play as
the **dealer**, type `/set bots 1`, `/set starting_bankroll 5000` and then `/set role house`: the bots bet against you and you make the
dealer's decisions. The house needs at least $5,000 to start, and if you lose it all the game ends.

`/?` lists every rule and `/set <rule> <value>` changes one (for example `/set decks 2` or `/set dealer_hits_soft_17 on`).
Rules are **locked during a game**: type `/end`, change what you like, then `/start` again.

All 27 rules, with options and defaults, are in [rules.md](rules.md).
