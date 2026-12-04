"""Reads the cosmetic IDs from a "Missing legacy cosmetic" issue (.github/ISSUE_TEMPLATE/cosmetic_ids.yml).

usage: python3 scripts/issue_ids.py cosmetics.json ISSUE_NUMBER < issue-body.md

The issue body is untrusted text. Only tokens that pass the same filter as the patch's
(EssentialCosmeticsManager.isValidCosmeticId) and harvest.py's are kept as IDs, so nothing else from the issue reaches
a command, commit or pull request. Tokens are upper-cased first ("top_hat" means TOP_HAT; IDs are always upper case).
Rejected tokens are only quoted back, shortened and inside code spans.

Adds the new IDs to the list (written exactly as harvest.py writes it) and writes, in the current folder:
- with new IDs: commit.txt (message), pr-title.txt and pr.md (pull request);
- without: comment.md (the reply to the issue).
Prints "new=N" and "close=true|false" (whether the issue is done) for $GITHUB_OUTPUT.
"""
import json
import re
import sys

SECTION = "### Cosmetic IDs"
VALID = re.compile(r"[A-Z0-9_]+")
EXCLUDED = {"ESSENTIAL_PURCHASE_CONFIRMATION"}
MAX_IDS = 500
MAX_INVALID_SHOWN = 20


def section(body):
    """The text under the form's "Cosmetic IDs" heading, up to the next heading."""
    out, inside = [], False
    for line in body.replace("\r\n", "\n").split("\n"):
        if line.strip() == SECTION:
            inside = True
            continue
        if inside and line.startswith("### "):
            break
        if inside:
            out.append(line)
    return "\n".join(out)


def tokens(text):
    for line in text.split("\n"):
        line = line.strip()
        if line.startswith("```") or line == "_No response_":
            continue
        for token in re.split(r"[\s,;]+", line):
            token = token.strip("`'\"*•")
            if re.search(r"[A-Za-z0-9]", token):  # skip bullets and other bare punctuation
                yield token


def parse(body, known):
    """(new, already known, invalid) IDs in the issue, each sorted."""
    new, already, invalid = set(), set(), set()
    for token in tokens(section(body)):
        cid = token.upper()
        if VALID.fullmatch(cid) and cid not in EXCLUDED:
            (already if cid in known else new).add(cid)
        else:
            invalid.add(token[:64])
    if len(new) > MAX_IDS:
        sys.exit(f"{len(new)} new IDs is more than {MAX_IDS}; open a pull request instead")
    return sorted(new), sorted(already), sorted(invalid)[:MAX_INVALID_SHOWN]


def code(token):
    return "`" + token.replace("`", "") + "`"


def bullets(ids):
    return "\n".join("- " + code(i) for i in ids)


def render(issue, new, known, invalid):
    """The files to write, by name."""
    skipped = ""
    if invalid:
        skipped = ("These aren't cosmetic IDs (upper-case letters, digits and underscores, like `TOP_HAT`), so I "
                   "skipped them:\n" + bullets(invalid))
    if not new:
        if known:
            parts = ["Thanks! These are already on the list, so every player gets them already:\n" + bullets(known)]
        else:
            parts = ["I couldn't find any cosmetic IDs in this issue."]
        if invalid:
            parts.append(skipped + "\n\nEdit the issue to fix them, and I'll check again.")
        return {"comment.md": "\n\n".join(parts) + "\n"}

    title = f"cosmetics: add {len(new)} from #{issue}"
    parts = [f"Adds the IDs from #{issue} to `cosmetics.json`:\n" + bullets(new)]
    if known:
        parts.append("Already on the list: " + ", ".join(code(i) for i in known) + ".")
    if invalid:
        parts.append(skipped)
    parts.append("The IDs pass the patch's filter, but nothing checks that Essential knows them: the next record run "
                 f"asks Essential for every ID on the list. Closes #{issue}.")
    return {
        "commit.txt": title + "\n\n" + "\n".join(new) + f"\n\nFrom #{issue}.\n",
        "pr-title.txt": title,
        "pr.md": "\n\n".join(parts) + "\n",
    }


def main(list_path, issue):
    with open(list_path, encoding="utf-8") as f:
        known_ids = json.load(f)
    new, known, invalid = parse(sys.stdin.read(), set(known_ids))
    if new:
        with open(list_path, "w", encoding="utf-8", newline="\n") as f:
            f.write(json.dumps(sorted(set(known_ids) | set(new)), indent=4) + "\n")
    for name, text in render(issue, new, known, invalid).items():
        with open(name, "w", encoding="utf-8", newline="\n") as f:
            f.write(text)
    print(f"new={len(new)}")
    # Nothing left to do once everything is already known and nothing needs fixing.
    print(f"close={'true' if not new and known and not invalid else 'false'}")


if __name__ == "__main__":
    if len(sys.argv) != 3 or not sys.argv[2].isdigit():
        sys.exit(__doc__)
    main(sys.argv[1], int(sys.argv[2]))
