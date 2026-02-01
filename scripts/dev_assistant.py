#!/usr/bin/env python3
"""Developer assistant: analyze linter output and provide actionable fixes.

Usage:
  python scripts/dev_assistant.py        # write report SUGGESTED_FIXES.md
  python scripts/dev_assistant.py --apply-stubs   # create in-repo odoo stubs if missing
  python scripts/dev_assistant.py --report-only  # only print summary (default)

What it does:
- Runs `ruff check .` and parses diagnostics lines.
- Groups issues by file and diagnostic code.
- Emits a detailed `SUGGESTED_FIXES.md` with suggested edits and reasoning for each finding.
- Provides safe actions that can be applied (create odoo stubs, add pyright pragmas or # type: ignore markers) when run with flags.

This tool is intentionally conservative: it does not auto-edit most source files unless explicitly asked to apply small, safe changes.
"""

# ruff: noqa: E501

from __future__ import annotations

import argparse
import re
import subprocess
import sys
from dataclasses import dataclass
from pathlib import Path
from typing import Dict, List

ROOT = Path(__file__).resolve().parent.parent
RUFF = ROOT / ".venv" / "bin" / "ruff"

# Regex to parse ruff output lines. Ruff prints: "CODE message  --> path:line:col"
RI = re.compile(r"^(?P<code>[A-Z0-9]+)\s+(?P<message>.+?)\s+-->\s+(?P<path>.+?):(?P<line>\d+):(?P<col>\d+)")

# Advisory mapping for common diagnostics
ADVICE: Dict[str, str] = {
    "reportMissingImports": (
        "Missing imports (e.g. `odoo`) usually mean the dependency isn't available in\n"
        "the dev environment. Options: install the dependency, add lightweight in-repo\n"
        "stubs (preferred for editor-only fixes), or wrap imports under `if TYPE_CHECKING:`\n"
        "with `# type: ignore[reportMissingImports]`.")
    ,
    "reportUnknownVariableType": (
        "Unknown variable types often come from dynamic frameworks (Odoo). Add\n"
        "explicit typing where feasible, or add `# type: ignore` to field declarations.\n"
        "Alternatively provide `.pyi` stubs in a small `odoo` package inside the repo.")
    ,
    "reportUnknownMemberType": (
        "Unknown member types (e.g. `fields.Char`) — same remedies as unknown variable types:\n"
        "stubs or selective `# type: ignore`.")
    ,
    "reportUntypedBaseClass": (
        "Base class type is unknown; editors cannot infer derived types. Add `# type: ignore`\n"
        "on the class declaration or provide a typed base stub in a small `odoo` stub module.")
    ,
    "E501": (
        "Line too long. Wrap long literals or split dicts/arguments across lines.\n"
        "Use implicit continuation inside parentheses or break JSON-like dicts onto multiple\nlines for readability.")
    ,
    "S101": (
        "Use of `assert` in non-test code is discouraged. Replace with explicit\n"
        "`if not cond: raise AssertionError('message')` or proper exception handling.\n"
        "For demo scripts you can configure the linter to allow asserts, but it's better\n"
        "to use explicit checks.")
    ,
    "PERF401": (
        "Consider replacing the loop that appends to a list with a list comprehension\n"
        "for performance and conciseness. Example: `lines = [transform(x) for x in items]`."
    ),
}

@dataclass
class Finding:
    code: str
    message: str
    path: Path
    line: int
    col: int


def run_ruff() -> str:
    """Run ruff check and return stdout/stderr as text."""
    cmd = [str(RUFF), "check", "."]
    try:
        p = subprocess.run(  # nosec  # noqa: S603
            cmd, cwd=str(ROOT), capture_output=True, text=True, check=False
        )
        return p.stdout + "\n" + p.stderr
    except FileNotFoundError:
        print("ruff executable not found at:", RUFF, file=sys.stderr)
        print("Make sure you run this in the project's venv ('.venv').", file=sys.stderr)
        sys.exit(1)


def parse_ruff(text: str) -> List[Finding]:
    findings: List[Finding] = []
    for line in text.splitlines():
        m = RI.search(line)
        if m:
            code = m.group("code").strip()
            msg = m.group("message").strip()
            path = Path(m.group("path")).resolve()
            line_no = int(m.group("line"))
            col = int(m.group("col"))
            findings.append(Finding(code=code, message=msg, path=path, line=line_no, col=col))
    return findings


def group_by_file(findings: List[Finding]) -> Dict[Path, List[Finding]]:
    out: Dict[Path, List[Finding]] = {}
    for f in findings:
        out.setdefault(f.path, []).append(f)
    return out


def suggestion_for(f: Finding) -> str:
    # Normalize common codes: ruff maps some pyright codes differently; prefer prefix checks
    for key in ADVICE:
        if f.code.startswith(key) or f.code == key:
            return ADVICE[key]
    # fallback
    return f"[{f.code}] {f.message}\nManual review recommended."


def write_report(grouped: Dict[Path, List[Finding]], outpath: Path) -> None:
    with outpath.open("w", encoding="utf-8") as fh:
        fh.write("# Suggested Fixes\n\n")
        fh.write("This file was generated by `scripts/dev_assistant.py`. Each section contains\n")
        fh.write("diagnostics found by `ruff` and a recommended action, plus reasoning and\n")
        fh.write("a suggested quick-edit snippet where applicable. Review before applying.\n\n")

        for path, items in sorted(grouped.items(), key=lambda x: str(x[0])):
            fh.write(f"## {path.relative_to(ROOT)}\n\n")
            for f in items:
                fh.write(f"- **{f.code}**: {f.message} (line {f.line}, col {f.col})\n\n")
                fh.write("  Suggested fix:\n\n")
                fh.write("```")
                fh.write("\n")
                fh.write(suggestion_for(f))
                fh.write("\n```")
                fh.write("\n\n")
            fh.write("---\n\n")

    print("Wrote suggestions to", outpath)


def ensure_odoo_stubs() -> None:
    """Create minimal `odoo` stub package if missing. Safe, idempotent."""
    pkg = ROOT / "odoo"
    if pkg.exists():
        print("`odoo` stub package already exists — skipping creation.")
        return

    print("Creating lightweight `odoo` stubs in repo to satisfy editor missing-imports...")
    pkg.mkdir(parents=True, exist_ok=True)
    (pkg / "__init__.py").write_text("from . import fields, models, http\n\n__all__ = ['fields','models','http']\n")
    (pkg / "fields.py").write_text(
        "class _Field:\n    def __init__(self, *args, **kwargs):\n        pass\n\nChar=_Field\nMany2one=_Field\nFloat=_Field\nDate=_Field\nSelection=_Field\n"
    )
    (pkg / "models.py").write_text("class Model: pass\n")
    (pkg / "http.py").write_text("def route(*a, **kw):\n    def dec(f):\n        return f\n    return dec\n\nclass Controller: pass\nclass request: pass\n")
    print("Created `odoo` stub package.")


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--apply-stubs", action="store_true", help="Create lightweight in-repo Odoo stubs if missing")
    parser.add_argument("--report-only", action="store_true", help="Only print report summary and exit")
    args = parser.parse_args()

    if args.apply_stubs:
        ensure_odoo_stubs()

    print("Running ruff to collect diagnostics. This may take a few seconds...")
    out = run_ruff()

    findings = parse_ruff(out)
    grouped = group_by_file(findings)

    report_path = ROOT / "SUGGESTED_FIXES.md"
    write_report(grouped, report_path)

    # Print a concise summary to stdout
    total = len(findings)
    print(f"Found {total} diagnostics across {len(grouped)} files.")
    if total == 0:
        print("No issues found by ruff — great!")
        return

    print("Summary by code:")
    counts: Dict[str, int] = {}
    for f in findings:
        counts[f.code] = counts.get(f.code, 0) + 1
    for code, c in sorted(counts.items(), key=lambda x: (-x[1], x[0])):
        print(f" - {code}: {c}")

    if not args.report_only:
        print("To apply safe fixes: run with `--apply-stubs` to create `odoo` stubs, then review SUGGESTED_FIXES.md and apply any manual edits.")


if __name__ == "__main__":
    main()
