"""Run offline from any directory with python -B check.py."""
import csv
import re
from pathlib import Path
from urllib.parse import unquote, urlsplit

ROOT = Path(__file__).resolve().parent
HEADERS = {'01-Hallucination-Hunt/failure_mode_catalogue.csv': 'test verification_method '
                                                     'tool prompt output '
                                                     'verified_evidence source '
                                                     'verdict correction '
                                                     'better_prompt',
 '02-Research-Brief-Draft/prompt_log.csv': 'number tool full_prompt purpose '
                                           'output_summary problem_found '
                                           'change_made',
 '02-Research-Brief-Draft/sources.csv': 'title publisher date url primary '
                                        'authority recency evidence bias '
                                        'claim_supported'}
PAGES = ['01-Hallucination-Hunt/README.md',
 '01-Hallucination-Hunt/bias_test.md',
 '02-Research-Brief-Draft/README.md',
 '02-Research-Brief-Draft/brief_draft_v1.md',
 '02-Research-Brief-Draft/peer_review/README.md',
 'README.md']


def require(ok, message):
    if not ok:
        raise ValueError(message)


def rows(name):
    with (ROOT / name).open(encoding="utf-8-sig", newline="") as stream:
        data = list(csv.reader(stream, strict=True))
    require(data and data[0] == HEADERS[name].split(), f"Check columns in {name}")
    for i, row in enumerate(data[1:], 2):
        require(len(row) == len(data[0]), f"Check {name} row {i}")
    return data[1:]


def check_files():
    for name in PAGES:
        require((ROOT / name).read_text(encoding="utf-8").strip(), f"Empty page: {name}")
    for name in HEADERS:
        rows(name)
    links = 0
    for p in ROOT.rglob("*"):
        parts = {part.lower() for part in p.relative_to(ROOT).parts}
        if parts & {".git", "__pycache__", ".venv"}:
            continue
        require(not p.is_symlink(), "Check for unexpected symbolic links")
        require(not parts & {"private", "submissions"}, "Move private drafts outside this repository")
        if not p.is_file():
            continue
        require(not p.name.lower().startswith((".env", "a1_", "a2_")) and
                p.suffix.lower() not in {".pem", ".key", ".p12", ".xlsx", ".xlsm"},
                "Remove private files before publication")
        if p.suffix.lower() not in {".md", ".csv", ".py", ".txt", ".yml", ".json", ".yaml"}:
            continue
        content = p.read_text(encoding="utf-8")
        require(not re.search(r"[\w.+-]+@[\w.-]+\.[a-zA-Z]{2,}|(?:github_pat_|ghp_|sk-)[\w-]{18,}", content),
                f"Check possible private information in {p.name}")
        if p.suffix != ".md":
            continue
        for target in re.findall(r"\]\(([^)]+)\)", content):
            url = urlsplit(target)
            if url.scheme or not url.path:
                continue
            dest = (p.parent / unquote(url.path)).resolve()
            if dest.is_dir():
                dest = dest / "README.md"
            require(dest.is_relative_to(ROOT) and dest.is_file(), f"Broken link in {p.name}")
            links += 1
    print(f"Validated {len(HEADERS)} CSV layouts and {links} local links.")


def check_day():
    cases = rows("01-Hallucination-Hunt/failure_mode_catalogue.csv")
    require(len({r[0] for r in cases if r[0] and r[3]}) >= 5, "Five distinct test prompts required")
    for i, r in enumerate(cases, 2):
        if r[7].strip():
            require(all(v.strip() for v in r[2:7]), f"Missing evidence for verdict on row {i}")
    print("Checked five failure types and evidence fields for recorded verdicts.")

if __name__ == "__main__":
    check_files()
    check_day()
