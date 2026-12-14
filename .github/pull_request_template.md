<!-- Title: Conventional Commits, e.g. `fix: keep wardrobe settings in the recording`. Only adding cosmetic IDs? Title
it `cosmetics: ...`; the checklist below is for code changes. -->

## What and why

<!-- What this changes, and the problem it solves. Link the issue: "Fixes #123". -->

## How it was tested

<!-- `mvn package` runs the unit tests. Say whether you recorded and replayed a game locally, and with which Essential
version. Recording with the account only runs in CI after the merge. -->

## Checklist

- [ ] `mvn package` passes.
- [ ] New code has unit tests; a change to what's recorded is covered in `RecordingTest` and `check_recording.py`.
- [ ] New Essential members the recorder uses are in `EssentialTargetsTest`.
- [ ] No recording, token or account data is committed.
- [ ] I followed the [AI policy](https://github.com/prometheusreengineering/minecraft-essential-data/blob/main/CONTRIBUTING.md#ai): I wrote or understand every line, and I'm the one discussing
      this PR.
