"""Check that the skill is ready to use on this machine. Prints one OK or FIX line per check.

Usage:
  python scripts/check_setup.py           check everything
  python scripts/check_setup.py --init    first create profile.md and config.json from the examples

Exits 0 when every check passes and 1 when something needs fixing. It never changes a file
that already exists and never sends anything anywhere.
"""
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile

from _common import ROOT, config_path, expand, load_json, utf8_console

utf8_console()
problems = 0

# Values that only appear in the shipped examples. Finding one means a file was not filled in.
EXAMPLE_MARKERS = [
    "Jane Doe", "janedoe", "example.com", "555-0100", "C:/Users/you", "Example State University",
    "123 Example St", "Springfield", "City, ST",
]


def ok(message):
    print("OK  ", message)


def fix(message):
    global problems
    problems += 1
    print("FIX ", message)


def shown(path):
    return path.replace(os.sep, "/")


def init():
    for example, target in (("profile.example.md", "profile.md"), ("config.example.json", "config.json")):
        dest = os.path.join(ROOT, target)
        if os.path.exists(dest):
            print("kept", shown(dest))
        else:
            shutil.copyfile(os.path.join(ROOT, example), dest)
            print("created", shown(dest))


def check_python():
    version = sys.version_info
    label = f"Python {version.major}.{version.minor}.{version.micro} at {shown(sys.executable)}"
    if version >= (3, 9):
        ok(label)
    else:
        fix(f"{label} is too old: install Python 3.9 or newer")


def check_pymupdf():
    try:
        import fitz  # noqa: F401
    except ImportError:
        requirements = os.path.join(ROOT, "requirements.txt")
        fix(f'PyMuPDF is not installed. Install it with this Python: -m pip install -r "{requirements}"')
        return False
    ok("PyMuPDF is installed")
    return True


def check_config():
    path = config_path()
    if not os.path.exists(path):
        fix(f"no config.json at {shown(path)}: run this script with --init, then fill it in")
        return None
    try:
        config = load_json(path)
    except json.JSONDecodeError as err:
        fix(f"config.json is not valid JSON ({err}). Write Windows paths with forward slashes: C:/Users/...")
        return None
    name = str(config.get("name") or "").strip()
    contact = str(config.get("contact_line") or "")
    if not name or any(marker in name + contact for marker in EXAMPLE_MARKERS):
        fix('config.json still has example values: set "name" and "contact_line" to the applicant\'s own')
    else:
        ok(f"config.json is filled in for {name}")
    base = os.path.dirname(os.path.abspath(path))
    out_dir = expand(config.get("output_dir") or "~/Downloads", base)
    try:
        os.makedirs(out_dir, exist_ok=True)
        with tempfile.NamedTemporaryFile(dir=out_dir, prefix="write_test_", delete=True):
            pass
        ok(f"cover letters will be saved to {shown(out_dir)}")
    except OSError as err:
        fix(f'cannot write to output_dir {shown(out_dir)} ({err}): set "output_dir" in config.json to a folder that exists')
    tracker = expand(config.get("tracker_csv") or "tracker.csv", base)
    ok(f"applications will be logged to {shown(tracker)}")
    return config


def check_profile():
    path = os.path.join(ROOT, "profile.md")
    if not os.path.exists(path):
        fix("no profile.md: run this script with --init, then fill it in")
        return
    with open(path, encoding="utf-8-sig") as f:
        text = f.read()
    left = [marker for marker in EXAMPLE_MARKERS if marker in text]
    if left:
        fix("profile.md still has example values: " + ", ".join(left))
    else:
        ok("profile.md has no example values left")
    # Any path to a PDF written in the profile (resumes, transcript) must exist.
    paths = re.findall(r"(?:(?<![\w/])[A-Za-z]:[\\/]|\\\\\w|~[\\/]|(?<![\w.:/%])/(?=\w))[^\r\n`\"<>|*?]*?\.pdf(?!\w)", text, flags=re.IGNORECASE)
    if not paths:
        fix("profile.md lists no resume PDF: add its full path (C:/... or ~/...) under 'Resume files'")
    for raw in dict.fromkeys(paths):
        full = expand(raw.strip())
        if os.path.isfile(full):
            ok(f"found {shown(full)}")
        else:
            fix(f"profile.md names a file that does not exist: {raw.strip()}")


def check_render():
    """Render a sample letter into a temporary folder to prove the PDF step works end to end."""
    with tempfile.TemporaryDirectory() as tmp:
        config = os.path.join(tmp, "config.json")
        letter = os.path.join(tmp, "letter.json")
        with open(config, "w", encoding="utf-8") as f:
            json.dump({"name": "Test Applicant", "contact_line": "City, ST", "output_dir": tmp}, f)
        with open(letter, "w", encoding="utf-8") as f:
            json.dump({"company": "Sample Co", "salutation": "Dear Team,", "paragraphs": ["A test paragraph."]}, f)
        env = dict(os.environ, JOB_APPLICATION_SKILL_CONFIG=config)
        script = os.path.join(ROOT, "scripts", "make_cover_letter.py")
        run = subprocess.run(
            [sys.executable, script, letter], env=env, capture_output=True, encoding="utf-8", errors="replace"
        )
        if run.returncode == 0 and any(name.endswith(".pdf") for name in os.listdir(tmp)):
            ok("a sample cover letter PDF rendered")
        else:
            fix("the sample cover letter did not render: " + (run.stderr or run.stdout or "").strip()[-300:])


def main():
    if "--init" in sys.argv[1:]:
        init()
    check_python()
    has_pdf = check_pymupdf()
    check_config()
    check_profile()
    if has_pdf:
        check_render()
    print()
    if problems:
        print(f"{problems} thing(s) to fix. Fix them and run this again.")
    else:
        print("Everything this script can check is ready.")
    print("Not checked here: the Claude in Chrome extension, and being signed in to your job sites in Chrome.")
    sys.exit(1 if problems else 0)


if __name__ == "__main__":
    main()
