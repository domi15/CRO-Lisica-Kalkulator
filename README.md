# Cro Lisica Calculator

A four-player scorekeeping app built with Python, Toga and Briefcase.

## Implemented

- Four player columns with editable initials and cumulative scores.
- One history row per round, showing the points awarded to each player.
- Round entry/editing with each player's desired score and actual score (0–8).
- Trump selection: No trump, Hearts, Diamonds, Clubs or Spades.
- Individual round deletion.
- Whole-game deletion with confirmation.
- Local JSON save file; game data persists between launches.

## Scoring rules

- Wrong prediction: actual points.
- Correct prediction: 20 + predicted points.
- If exactly one player predicts correctly in a round, that player gets another 30 points
