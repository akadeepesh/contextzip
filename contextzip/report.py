"""
report.py — writes the full plain-text report file for a packaging run.

The terminal now only ever prints one line per step (see cli_display.py).
Everything that used to fill the screen — the excluded-directory
breakdown, the full included/excluded file list, per-file warning
detail — is written here instead, once per run, alongside the ZIP it
describes. `contextzip -v` still prints the same detail inline for
people who want it in-terminal without opening a file.
"""

from __future__ import annotations

import datetime as _dt
from collections import Counter
from pathlib import Path

from contextzip.applier import inbox_dir
from contextzip.cli_display import human_size
from contextzip.filters import summarise_exclusions
from contextzip.tokens import estimate_tokens, format_tokens


def report_path_for(zip_path: Path) -> Path:
    """The report path that sits next to a given zip: codebase.zip -> codebase.report.txt."""
    return zip_path.with_name(zip_path.stem + ".report.txt")


def write_scan_report(
    *,
    zip_path: Path,
    project_dir: Path,
    detection,
    resolved,
    mode: str,
    ai_prompt: str | None = None,
    ai_selected: list[Path] | None = None,
    ai_selection=None,
    large_file_warn_bytes: int,
    redacted: list[tuple[Path, list[str]]] | None = None,
    skipped_in_zip: list[tuple[Path, str]] | None = None,
    tokens=None,
    trimmed: list[tuple[str, int]] | None = None,
) -> Path:
    """
    Write the full scan/package report next to *zip_path*.

    *tokens*, a TokenReport for the included files, adds real counts: a
    per-folder breakdown and a token column in the file list. *trimmed*,
    [(path, tokens)] that --trim left out, gets its own section.

    Returns the report path. Never raises — a failure to write the report
    should never fail the actual packaging run, so callers may wrap this
    in a try/except and just skip mentioning it on failure.
    """
    lines: list[str] = []
    w = lines.append

    w("contextzip report")
    w(f"generated : {_dt.datetime.now().isoformat(timespec='seconds')}")
    w(f"project   : {project_dir}")
    w(f"mode      : {mode}")
    w("")

    w("Detection")
    if detection.is_unknown:
        w("  ecosystem : unknown — base rules only")
    else:
        for name in detection.ecosystems:
            src = detection.sources.get(name)
            loc = f" ({src}/)" if src and src != "." else ""
            w(f"  ecosystem : {name}{loc}")
        w(f"  confidence: {detection.confidence}")
    w(f"  rules     : {', '.join(detection.rule_modules)}")
    w("")

    total = len(resolved.included) + len(resolved.excluded)
    included_size = sum(resolved.size_of(p) for p in resolved.included)
    binary = set(resolved.binary_files)
    text_size = sum(resolved.size_of(p) for p in resolved.included if p not in binary)
    w("Files")
    if mode != "git-changes":
        w(f"  scanned  : {total + len(resolved.skipped)}")
    token_text = tokens.label() if tokens is not None else format_tokens(estimate_tokens(text_size))
    w(f"  included : {len(resolved.included)} ({human_size(included_size)}, {token_text})")
    if tokens is not None:
        w(f"  tokens   : {tokens.label()}, counted with {tokens.method}")
    if mode != "git-changes":
        w(f"  excluded : {len(resolved.excluded)}")
    if resolved.skipped:
        w(f"  skipped  : {len(resolved.skipped)}")
    w("")

    if tokens is not None and tokens.by_file:
        w(f"Tokens ({tokens.method})")
        for path, n in tokens.by_dir(1):
            w(f"  {path:<28} {n:>10,}  {_percent(n, tokens.total):>4}")
        w("")

    if mode != "git-changes" and resolved.excluded:
        w("Excluded directories / files")
        buckets = summarise_exclusions(resolved.excluded, project_dir)
        for label, count in buckets.items():
            w(f"  {label:<30} {count} file{'s' if count != 1 else ''}")
        w("")

    w("Included files")
    by_file = tokens.by_file if tokens is not None else None
    for p in sorted(resolved.included):
        try:
            rel = p.relative_to(project_dir).as_posix()
            size = human_size(resolved.size_of(p))
        except ValueError:
            rel, size = str(p), "?"
        if by_file is None:
            w(f"  {rel:<60} {size}")
        else:
            count = by_file.get(rel)
            w(f"  {rel:<60} {size:>10} {'' if count is None else f'{count:,}':>10}")
    w("")

    if trimmed:
        w(f"Trimmed to fit ({len(trimmed)} file{'' if len(trimmed) == 1 else 's'}, {sum(n for _r, n in trimmed):,} tokens)")
        for rel, n in trimmed:
            w(f"  {rel:<60} {n:>10,}")
        w("")

    if ai_prompt is not None:
        w("AI selection")
        w(f'  prompt   : "{ai_prompt}"')
        w(f"  selected : {len(ai_selected or [])} file(s)")
        if ai_selection is not None:
            w("  by       : " + ("Gemini, from paths and sizes" if ai_selection.method == "gemini" else "a search on this machine"))
            for p in ai_selected or []:
                words = ai_selection.reasons.get(p)
                if words or ai_selection.smart:
                    why = f"matches: {', '.join(words)}" if words else "close in meaning"
                    w(f"  {p.relative_to(project_dir).as_posix():<60} {why}")
        w("")

    if resolved.large_files:
        w(f"Large files (>= {human_size(large_file_warn_bytes)})")
        for p, size in resolved.large_files:
            rel = p.relative_to(project_dir).as_posix()
            w(f"  {rel:<60} {human_size(size)}")
        w("")

    if resolved.binary_files:
        w("Binary files (AI tools may not read these)")
        for p in resolved.binary_files:
            rel = p.relative_to(project_dir).as_posix()
            w(f"  {rel}")
        w("")

    if redacted:
        w("Redacted secrets")
        for rel, names in redacted:
            counts = Counter(names)
            summary = ", ".join(
                f"{name} x{n}" if n > 1 else name for name, n in counts.items()
            )
            w(f"  {rel.as_posix():<60} {summary}")
        w("")

    explicit = getattr(resolved, "explicitly_included", None)
    if explicit:
        w("Included because you named them (normally excluded)")
        for p in explicit:
            w(f"  {p.relative_to(project_dir).as_posix()}")
        w("")

    if skipped_in_zip:
        w("Left out of the ZIP")
        for p, reason in skipped_in_zip:
            try:
                rel = p.relative_to(project_dir).as_posix()
            except ValueError:
                rel = str(p)
            w(f"  {rel} — {reason}")
        w("")

    if resolved.skipped:
        w("Skipped files (unreadable or dangling symlink)")
        for p, reason in resolved.skipped:
            w(f"  {p.name} — {reason}")
        w("")

    report_path = report_path_for(zip_path)
    try:
        report_path.parent.mkdir(parents=True, exist_ok=True)
        report_path.write_text("\n".join(lines) + "\n", encoding="utf-8")
    except OSError:
        return None
    return report_path


def _percent(part: int, total: int) -> str:
    return f"{round(part * 100 / total)}%" if total else "0%"


def write_apply_report(
    *,
    project_dir: Path,
    plan,
    result=None,
) -> Path | None:
    """
    Write the full apply-zip report (every file + status) into
    .contextzip/inbox/ — always there, regardless of where the zip that
    was applied actually lives. Returns the report path, or None on
    failure.

    `apply-zip <path>` accepts an explicit path anywhere on disk (not
    just the inbox), and that path is meant to be left alone afterwards
    rather than moved — see `archive_applied_zip`. The report used to
    follow the same "leave it where the zip is" rule, which meant
    pointing apply-zip at a zip sitting in the project root (or anywhere
    else outside .contextzip/inbox/) dropped a stray
    `<name>.apply-report.txt` right there, cluttering the repo as an
    untracked file. The report itself doesn't need to travel with the
    zip the way an archived copy would, so it always goes to the one
    place these reports are expected to live.
    """
    lines: list[str] = []
    w = lines.append

    w("contextzip apply report")
    w(f"generated : {_dt.datetime.now().isoformat(timespec='seconds')}")
    w(f"project   : {project_dir}")
    w(f"zip       : {plan.zip_path}")
    snap = getattr(plan, "snapshot", None)
    if snap:
        how = "named in the reply's CONTEXTZIP.md" if getattr(plan, "matched_by_guide", False) else "best match by content"
        w(f"snapshot  : #{snap} ({how})")
    else:
        w(f"snapshot  : {plan.manifest_path if plan.has_manifest else 'none found'}")
    if getattr(plan, "manifest_note", None):
        w(f"            {plan.manifest_note}")
    if getattr(plan, "rule", None) is not None:
        w(f"paths     : remapped {plan.rule.describe()}")
    w("")

    w("Files")
    for e in plan.entries:
        w(f"  {e.display_path:<60} {e.status.value}")
        if getattr(e, "moved", False):
            w(f"  {'':<60}   from {e.source_name} ({e.how})")
        if getattr(e, "moved_from", None) and e.moved_from not in (e.note or ""):
            w(f"  {'':<60}   moved from {e.moved_from}")
        if getattr(e, "note", ""):
            w(f"  {'':<60}   {e.note}")
        if getattr(e, "candidates", None) and not e.rel_path:
            w(f"  {'':<60}   could be: {', '.join(e.candidates)}")
    w("")

    if getattr(plan, "ignored", None):
        w("Ignored entries (contextzip's own files, OS junk)")
        for name in plan.ignored:
            w(f"  {name}")
        w("")

    if result is not None:
        w("Result")
        w(f"  written : {len(result.written)}")
        for rel in result.written:
            w(f"    {rel}")
        skipped = getattr(result, "skipped", [])
        if skipped:
            w(f"  skipped : {len(skipped)}")
            for rel in skipped:
                w(f"    {rel}")
        removed = getattr(result, "removed", [])
        if removed:
            w(f"  removed : {len(removed)}")
            for rel in removed:
                w(f"    {rel}")
        for rel, reason in getattr(result, "not_removed", []):
            w(f"  kept    : {rel} — {reason}")
        if getattr(result, "zip_kept", False):
            w("  zip     : kept in the inbox — some files still need a decision")
        else:
            w(f"  archived: {result.applied_zip_path}")
        w("")

    report_path = inbox_dir(project_dir) / (plan.zip_path.stem + ".apply-report.txt")
    try:
        report_path.parent.mkdir(parents=True, exist_ok=True)
        report_path.write_text("\n".join(lines) + "\n", encoding="utf-8")
    except OSError:
        return None
    return report_path
