"""Shared helpers: where the skill lives, config loading, and console output that is safe on Windows."""
import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def utf8_console():
    """Windows consoles default to a legacy code page; a company name with an accent would crash print()."""
    for stream in (sys.stdout, sys.stderr):
        try:
            stream.reconfigure(encoding="utf-8", errors="replace")
        except Exception:
            pass


def expand(path, base=ROOT):
    """Expand ~ and environment variables; a relative path is relative to `base`."""
    if not path:
        return path
    path = os.path.expandvars(os.path.expanduser(path))
    return os.path.normpath(path if os.path.isabs(path) else os.path.join(base, path))


def config_path():
    return os.environ.get("JOB_APPLICATION_SKILL_CONFIG") or os.path.join(ROOT, "config.json")


def load_json(path):
    # utf-8-sig also accepts files saved with a byte order mark, which Windows PowerShell adds.
    with open(path, encoding="utf-8-sig") as f:
        return json.load(f)


def read_input(path, kind):
    """Load a JSON file the caller passed on the command line, with a plain message on failure."""
    try:
        data = load_json(path)
    except FileNotFoundError:
        sys.exit(f"ERR no such file: {path}")
    except (json.JSONDecodeError, UnicodeDecodeError) as err:
        sys.exit(f"ERR {path} is not valid JSON ({err})")
    if not isinstance(data, kind):
        sys.exit(f"ERR {path} must contain a JSON {'object' if kind is dict else 'array'}")
    return data


def load_config():
    path = config_path()
    if not os.path.exists(path):
        sys.exit(f"no config at {path}: copy config.example.json to config.json and fill it in")
    try:
        config = load_json(path)
    except json.JSONDecodeError as err:
        sys.exit(
            f"{path} is not valid JSON ({err}). "
            "Write Windows paths with forward slashes, for example C:/Users/you/Downloads."
        )
    if not isinstance(config, dict):
        sys.exit(f"{path} must contain a JSON object, like config.example.json")
    base = os.path.dirname(os.path.abspath(path))
    config["output_dir"] = expand(config.get("output_dir") or "~/Downloads", base)
    config["tracker_csv"] = expand(config.get("tracker_csv") or "tracker.csv", base)
    return config
