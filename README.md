# Board Game Calculator

A four-player scorekeeping app built with Python, Toga and Briefcase.

## Implemented

- Four player columns with editable initials and cumulative scores.
- One history row per round, showing the points awarded to each player.
- Round entry/editing with each player's desired score and actual score (0–8).
- Trump selection: No trump, Hearts, Diamonds, Clubs or Spades.
- Individual round deletion.
- Whole-game deletion with confirmation.
- Local JSON save file; game data persists between launches.
- Scores recalculate automatically after edits or deletions.

## Scoring rules

- Wrong prediction: actual points.
- Correct prediction: 20 + predicted points.
- If exactly one player predicts correctly in a round, that player gets another 30 points.
- Zero is a valid prediction and receives the same bonuses.

## Requirements

Python 3.10+ is recommended. Install Briefcase:

```bash
python -m pip install --upgrade briefcase
```

## Run on your computer

From this project directory:

```bash
briefcase dev
```

Depending on your operating system, Briefcase may need to install the corresponding Toga desktop backend.

## Build for Android

Android builds are best performed on Linux or macOS. On Windows, use WSL2 with a supported Linux distribution.

```bash
briefcase create android
briefcase build android
briefcase run android
```

To create a distributable Android App Bundle:

```bash
briefcase package android
```

The first Android build can take a while because Briefcase downloads and configures the Android toolchain. Follow the current Briefcase Android prerequisites:
https://briefcase.beeware.org/en/stable/how-to/building/android/

## Notes

- The four player names and round history are stored locally in the app's data directory.
- The current implementation uses a simple native Toga interface. It is a functional starting version, not a fully polished Play Store release.
- The project has not been built or tested on a physical Android device in this environment.
