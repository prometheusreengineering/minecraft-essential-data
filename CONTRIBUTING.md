# Contributing

Want help contributing? Join the [Discord](https://discord.gg/BFDWmPfmXg)!

This repository records the test account's Essential session for the
[Essential patch](https://github.com/prometheusreengineering/minecraft-essential)'s CI, and keeps the list of cosmetic
IDs the patch asks for. Problems with the patch itself go to its repository.

Please use [Conventional Commits](https://www.conventionalcommits.org/en/v1.0.0/) in your pull request titles.

## Cosmetic Contributions

IDs of cosmetics Essential no longer sells go in `cosmetics.json`: see the README's
[Contributing cosmetic IDs](README.md#contributing-cosmetic-ids), and the patch's
[CONTRIBUTING.md](https://github.com/prometheusreengineering/minecraft-essential/blob/main/CONTRIBUTING.md#cosmetic-contributions)
for where to find them on your computer.

## Code Contributions

### Building and testing

`scripts/fetch-essential.sh` puts Essential's Fabric 1.20.1 build in `lib/essential.jar` (compile time only; it isn't
redistributed), then `mvn -B package` builds and tests both modules (it needs JDK 25):
- `recorder`: a Fabric mod that runs next to plain Essential in the recording game. It asks Essential for every ID in
  `cosmetics.json`, as the patch does, and attaches Essential's own packet log, filtered and neutralized, as
  `recording.jsonl`.
- `cm-replay`: Essential's connection manager on `ws://127.0.0.1:47801`, answered from a recording, and Mojang's join
  endpoint and discovery document (`/discovery`, for Minecraft 26.3+) on `http://127.0.0.1:47802`.

The tests: `RecordingTest` covers the recording's filter, `EssentialTargetsTest` checks every Essential member the
recorder uses against the jar's bytecode, and `SessionTest` and `ReplayServerTest` cover the replay.

Every pull request runs `build.yml`: the same build on Linux and Windows, with no secrets and no game. Recording only ever runs from main
(see the README's [token](README.md#the-token) section), so a change to the recorder is first recorded with the account
after it's merged. Record locally first when you change it (README, [Locally](README.md#locally)).

### Rules

- **The recording is public.** `Recording.java` keeps a narrow allowlist of packets and neutralizes the unlocked,
  outfit and emote-wheel ones; `scripts/check_recording.py` enforces the same rules before anything is published. When
  the recording changes, change both, and keep `RecordingTest` covering it.
- **The recording format is the contract with cm-replay**, and both live here. Every line is one of Essential's
  `infra-logs` JSON lines. Cosmetic requests are answered by ID from every recorded `ServerCosmeticsPopulatePacket`;
  other requests are matched by name plus canonical JSON (`Session`).
- **A new Essential member the recorder uses** goes in `EssentialTargetsTest`. Essential's `State` types are in
  elementa, nested in Essential's jar and not on the compile class path, so they're read reflectively.
- **The recorder registers its mixin like the patch does on Fabric** (`RecorderFabric`), because Essential's classes
  load through its own loader.
- **Nothing from a pull request runs next to the token.** `check-ids.yml` signs in for pull requests, but only from
  main, and takes only the pull request's `cosmetics.json`, as data, filtered by `scripts/pr_ids.py`.

### AI

The use of AI-generated code is allowed so long as
 - It is used alongside human-generated code (fully vibe-coded PRs are not allowed)
 - You are the one creating and discussing the PR. We do not want to talk to your agent.
 - You are able to explain the code your agent has written as if you wrote it.
