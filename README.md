# minecraft-essential-data

Data for [Prometheus' Essential patch](https://github.com/prometheusreengineering/minecraft-essential), kept up to date
by a job that runs several times a day.

[![Record](https://img.shields.io/github/actions/workflow/status/prometheusreengineering/minecraft-essential-data/record.yml?branch=main&style=for-the-badge&label=Record)](https://github.com/prometheusreengineering/minecraft-essential-data/actions/workflows/record.yml)
[![Build](https://img.shields.io/github/actions/workflow/status/prometheusreengineering/minecraft-essential-data/build.yml?branch=main&style=for-the-badge&label=Build)](https://github.com/prometheusreengineering/minecraft-essential-data/actions/workflows/build.yml)
[![Discord](https://img.shields.io/discord/1197794960985043034?style=for-the-badge&label=Discord&color=rgb(88%2C%20101%2C%20242)%20)](https://discord.gg/BFDWmPfmXg)

- **`cosmetics.json`**: every Essential cosmetic id seen so far. The patch downloads it at startup and asks Essential
  for those ids, so cosmetics keep working after they leave the store. The job adds each new id it sees, and never
  removes one.
- **The `snapshot` branch**: a test fixture for the patch's CI. It holds:
  - `recording.jsonl`: one recorded Essential session, cosmetics side only;
  - `cm-replay.jar`, which serves the recording to test clients on loopback;
  - `manifest.json`: when it was recorded, the Essential version, the run.

  The patch's CI replays it to every Minecraft version and loader it tests, so none of those clients needs an
  account. It is not a service for players.

## How it works

`record.yml` is scheduled hourly, on main only (GitHub runs it a few times a day):

1. Resolve the latest Essential release on Modrinth (`scripts/latest-essential.sh`) and fetch its Fabric 1.20.1
   build (`scripts/fetch-essential.sh`).
2. Build `recorder/` and `cm-replay/`, and run their unit tests.
3. Start one game with [Verity](https://github.com/prometheusreengineering/verity): Fabric 1.20.1, plain Essential (no
   Prometheus patch) and the recorder mod, signed in with the test account.
4. In the game, the recorder:
   - accepts Essential's Terms of Service in the sandboxed instance;
   - asks for every id in `cosmetics.json`, as the patch does;
   - waits until the server has answered;
   - attaches Essential's own packet log (`infra-logs`), filtered and neutralized (`recorder/.../Recording.java`).
5. `scripts/check_recording.py` rejects the recording unless it is servable and holds nothing about the account.
6. `scripts/harvest.py` adds new ids to `cosmetics.json` and commits them to main.
7. The recording, `cm-replay.jar` and `manifest.json` replace the single commit on `snapshot`.

If two runs in a row fail, the Alert job opens a "Recording is failing" issue (one at a time; a single failure is
usually a blip, like Maven Central rate-limiting the runner); the next successful run closes it. The issue says what
to do when the account's token is the cause.

**What the recording keeps:** the cosmetics side of the session: cosmetics, categories, types, the store, wardrobe
settings and disabled features.

**What it drops or replaces:**
- Chat, friends, profile, media, skins and everything else are dropped.
- The account's unlocked cosmetics are emptied.
- Its outfits and emote wheels become one blank outfit (default Steve skin) and one blank emote wheel.

[CONTRIBUTING.md](CONTRIBUTING.md) explains how the recorder and cm-replay work.

## Contributing cosmetic IDs

The job only sees what Essential's store shows now. Cosmetics that left the store before they were recorded need
someone who still has their IDs. An ID is upper-case letters, digits and underscores, like `TOP_HAT`.

- Open a pull request adding them to `cosmetics.json`, with a title starting with `cosmetics:`; or
- [open an issue](https://github.com/prometheusreengineering/minecraft-essential-data/issues/new?template=cosmetic_ids.yml) with the IDs.
  `cosmetic-ids.yml` turns it into a pull request (`scripts/issue_ids.py` keeps only valid IDs), which a maintainer
  reviews and merges.

`check-ids.yml` signs one game in, asks Essential for the IDs a pull request adds, and sets the pull request's
"Cosmetic IDs" status, failing if Essential sends nothing for any of them, so a misspelled ID never reaches the list.
It also rejects a list that isn't sorted and formatted like `harvest.py` writes it. It runs by itself on pull requests
from issues; for any other, a maintainer starts it with `gh workflow run check-ids.yml -f pr=NUMBER`.

The patch's [CONTRIBUTING.md](https://github.com/prometheusreengineering/minecraft-essential/blob/main/CONTRIBUTING.md#cosmetic-contributions)
says where to find IDs on your computer. Once an ID is here, every player gets it at their next startup.

## The token

`VERITY_MSA_REFRESH_TOKEN` (from `verity account ci-token <name>`) lives only in the `verity-account` environment,
which is limited to deployment branch `main`, so the only code that runs next to the token is code merged to main:
- `build.yml` runs a pull request's code, with no secrets and no game.
- `check-ids.yml` never runs on pull request events, only from main: called by `cosmetic-ids.yml` or started by a
  maintainer. It reads the pull request's `cosmetics.json` as data, keeps only IDs that pass the patch's filter
  (`scripts/pr_ids.py`), and records with main's code and those IDs. It never checks out or runs anything from the
  pull request.

Verity never passes the refresh token itself to the game.

## Locally

```bash
scripts/fetch-essential.sh               # lib/essential.jar (needs jq)
mvn -B package
java -jar verity-cli.jar account login   # once, with the account to record with
java -jar verity-cli.jar run verity-record.json
python3 scripts/check_recording.py verity-report/targets/1.20.1-fabric/attachments/recording.jsonl
java -jar cm-replay/target/cm-replay.jar verity-report/targets/1.20.1-fabric/attachments/recording.jsonl
```

`cm-replay` listens on `ws://127.0.0.1:47801` (Essential's connection manager) and `http://127.0.0.1:47802` (Mojang's
join endpoint, and at `/discovery` a discovery document pointing there for Minecraft 26.3+, through
[jsonproxy](https://github.com/prometheusreengineering/jsonproxy)). See the patch repo's
`verity.json` for how its test clients are pointed at them.

## Disclaimer

This project is intended for educational purposes only. We are not responsible for any damage caused by this project.

Prometheus is not affiliated with or endorsed by Essential or its developers. Essential and its cosmetics belong to
their owners. Using Prometheus may go against Essential's terms of service: you use it at your own risk, including to
your Essential account.

## License

AGPL-3.0-or-later © Prometheus Reengineering
