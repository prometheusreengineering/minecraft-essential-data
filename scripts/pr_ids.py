"""Checks the cosmetic IDs a pull request adds to cosmetics.json against Essential (.github/workflows/check-ids.yml).

usage:
  python3 scripts/pr_ids.py new cosmetics.json PR_LIST   prints "ids=..." (the IDs PR_LIST adds) for $GITHUB_OUTPUT
  python3 scripts/pr_ids.py merge cosmetics.json         adds the IDs in $IDS, for the recorder to ask for
  python3 scripts/pr_ids.py known recording.jsonl        prints "unknown=N"; fails unless Essential sent every ID in $IDS

PR_LIST is the pull request's cosmetics.json: untrusted. It must be the list harvest.py writes (sorted, unique, valid
IDs, the same formatting), and only IDs that pass the same filter as the patch's (EssentialCosmeticsManager
.isValidCosmeticId) reach the output, so nothing else from it reaches the job that signs in. Rejected entries are only
quoted back JSON-escaped and shortened, so they can't start a workflow command.
"""
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from harvest import EXCLUDED, VALID, recorded_ids  # noqa: E402

MAX_IDS = 500
MAX_BYTES = 1 << 20
MAX_SHOWN = 20


def valid(cid):
    return isinstance(cid, str) and VALID.fullmatch(cid) is not None and cid not in EXCLUDED


def formatted(ids):
    """cosmetics.json as harvest.py and issue_ids.py write it."""
    return json.dumps(sorted(set(ids)), indent=4) + "\n"


def quote(value):
    """A rejected entry, safe in a summary: JSON-escaped, shortened, in a code span."""
    return "`" + json.dumps(value if isinstance(value, str) else repr(value))[:66].replace("`", "'") + "`"


def summary(text):
    path = os.environ.get("GITHUB_STEP_SUMMARY")
    if path:
        with open(path, "a", encoding="utf-8") as f:
            f.write(text + "\n")
    else:
        print(text, file=sys.stderr)


def count(n, one, many):
    return f"{n} {one if n == 1 else many}"


def code_list(ids):
    return "\n".join("- `" + i + "`" for i in ids)


def fail(message, details=""):
    summary("### " + message + ("\n\n" + details if details else ""))
    # stderr: stdout goes to $GITHUB_OUTPUT. The runner reads workflow commands from both.
    print("::error file=cosmetics.json::" + message, file=sys.stderr)
    sys.exit(1)


def read_list(path):
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def cmd_new(list_path, pr_path):
    known = set(read_list(list_path))
    if os.path.getsize(pr_path) > MAX_BYTES:
        fail(f"cosmetics.json is over {MAX_BYTES} bytes")
    with open(pr_path, "rb") as f:
        raw = f.read()
    try:
        text = raw.decode("utf-8")
        ids = json.loads(text)
    except (UnicodeDecodeError, ValueError) as e:
        fail("cosmetics.json isn't valid JSON", "`" + str(e).replace("`", "") + "`")
    if not isinstance(ids, list):
        fail("cosmetics.json must be a JSON list of IDs")
    bad = [quote(i) for i in ids if not valid(i)]
    if bad:
        fail(count(len(bad), "entry isn't a cosmetic ID", "entries aren't cosmetic IDs")
             + " (upper-case letters, digits and underscores, like TOP_HAT)",
             "\n".join("- " + b for b in bad[:MAX_SHOWN]))
    if text.replace("\r\n", "\n") != formatted(ids):
        fail("cosmetics.json isn't sorted and formatted like harvest.py writes it",
             "One ID per line, sorted, no duplicates, 4-space indent, a newline at the end.")
    added = sorted(set(ids) - known)
    removed = sorted(known - set(ids))
    if len(added) > MAX_IDS:
        fail(f"{len(added)} new IDs is more than {MAX_IDS} per pull request")
    if removed:
        summary(f"### Removes {count(len(removed), 'ID', 'IDs')}\n\n" + code_list(removed))
    if added:
        summary(f"### Adds {count(len(added), 'ID', 'IDs')}\n\n" + code_list(added)
                + "\n\nThe next job asks Essential for them.")
    else:
        summary("### Adds no IDs\n\nNothing to ask Essential.")
    print("ids=" + " ".join(added))


def env_ids():
    ids = os.environ.get("IDS", "").split()
    if not ids or not all(valid(i) for i in ids) or len(ids) > MAX_IDS:
        sys.exit(f"$IDS must hold 1 to {MAX_IDS} valid cosmetic IDs")
    return sorted(set(ids))


def cmd_merge(list_path):
    ids = env_ids()
    known = read_list(list_path)
    with open(list_path, "w", encoding="utf-8", newline="\n") as f:
        f.write(formatted(set(known) | set(ids)))
    print(f"{list_path} now holds the {count(len(ids), 'new ID', 'new IDs')}, for the recorder to ask for.")


def cmd_known(recording):
    ids = env_ids()
    seen = recorded_ids(recording)
    if not seen:
        sys.exit(f"{recording} has no cosmetics")
    unknown = [i for i in ids if i not in seen]
    print(f"unknown={len(unknown)}")
    if unknown:
        fail(f"Essential doesn't know {len(unknown)} of the {count(len(ids), 'new ID', 'new IDs')}",
             code_list(unknown) + "\n\nIt sent nothing for these when asked. Check their spelling, or remove them; "
             "Essential may also have deleted the cosmetic for good.")
    summary(f"### Essential knows the {count(len(ids), 'new ID', 'new IDs')}")


def main(argv):
    if len(argv) == 4 and argv[1] == "new":
        cmd_new(argv[2], argv[3])
    elif len(argv) == 3 and argv[1] == "merge":
        cmd_merge(argv[2])
    elif len(argv) == 3 and argv[1] == "known":
        cmd_known(argv[2])
    else:
        sys.exit(__doc__)


if __name__ == "__main__":
    main(sys.argv)
