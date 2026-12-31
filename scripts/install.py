#!/usr/bin/env python3
"""Install the shared personal AI workflow for Claude Code and Antigravity.

One source of truth lives in this repository:

  ai-workflow/WORKFLOW.md      shared working agreements Claude and Antigravity read
  skills/shared/<name>         generic skills, installed once into ~/.agents/skills
  entry/claude-CLAUDE.md       the block merged into ~/.claude/CLAUDE.md
  entry/antigravity-AGENTS.md  the global rules installed as ~/.gemini/config/AGENTS.md
  claude/hooks/<name>          hook scripts, installed into ~/.claude/hooks
  claude/statusline.sh         the status line script, installed as ~/.claude/statusline.sh
  claude/settings.json         reference settings merged into ~/.claude/settings.json
  antigravity/hooks.json       reference hooks merged into ~/.gemini/config/hooks.json
  antigravity/pstack-models.md Antigravity pstack model sheet
  antigravity/bin/<name>       helper scripts, installed into ~/.local/bin

Claude sees the shared skills through per-skill symlinks in ~/.claude/skills/,
and Antigravity IDE sees them through per-skill symlinks in
~/.gemini/config/skills/ (while ~/.gemini/AGENTS.md symlinks to
~/.gemini/config/AGENTS.md). Keeping both skills directories as real folders
lets Claude-only skills live in ~/.claude/skills/ and Antigravity-only skills
live in ~/.gemini/config/skills/, while every shared method stays edited in one
place under ~/.agents/skills/. Every reference to WORKFLOW.md is stored as the
placeholder {{WORKFLOW_MD}} (and its directory as {{WORKFLOW_DIR}}) and
rendered at install time, which is what makes the repository portable between
machines. {{WORKFLOW_MD}} becomes the `~/` form Claude Code and Antigravity
document for imports when the file is under the home directory, and an absolute
path otherwise.
"""

from __future__ import annotations

import argparse
import copy
import json
import os
from pathlib import Path
import shlex
import shutil
import sys

REPO_ROOT = Path(__file__).resolve().parents[1]

TOKEN = "{{WORKFLOW_MD}}"
DIR_TOKEN = "{{WORKFLOW_DIR}}"
BEGIN = "<!-- BEGIN shared-ai-workflow -->"
END = "<!-- END shared-ai-workflow -->"

SHARED_SKILLS = (
    "test-driven-development",
    "diagnosing-bugs",
    "grill-me",
    "deslopify",
    "junior-to-senior",
    "last-20-percent",
    "handoff",
    "improve-codebase-architecture",
    "boss-mode",
)
# Skills and roles this setup used to install. An upgrade retires them instead of
# leaving a stale one behind for Claude to offer.
RETIRED = ("skills/goal", "agents/fresh-reviewer.md", "agents/haiku-worker.md",
           "agents/sonnet-worker.md", "skills/orca-cli", "skills/orca-computer-use",
           "skills/orchestration")

IGNORE = shutil.ignore_patterns("__pycache__", "*.py[co]", ".DS_Store")


class Plan:
    """An ordered, inspectable set of filesystem changes."""

    def __init__(self, home: Path, install_roots: tuple[Path, ...]) -> None:
        self.home = home
        self.install_roots = install_roots
        self.copies: list[tuple[Path, Path, bool]] = []      # source, target, render
        self.trees: list[tuple[Path, Path]] = []             # source dir, target dir
        self.links: list[tuple[Path, Path]] = []             # link, target
        self.blocks: list[tuple[Path, str]] = []             # entry file, block body
        self.settings: list[tuple[Path, Path]] = []          # settings file, reference
        self.retire: list[Path] = []                         # paths to remove if present
        self.unwraps: list[Path] = []                        # legacy dir symlinks to replace with real dirs

    def targets(self) -> list[Path]:
        return (
            [target for _, target, _ in self.copies]
            + [target for _, target in self.trees]
            + [link for link, _ in self.links]
            + [path for path, _ in self.blocks]
            + [path for path, _ in self.settings]
            + list(self.retire)
        )

    def sources(self) -> list[Path]:
        return (
            [source for source, _, _ in self.copies]
            + [source for source, _ in self.trees]
        )


def paths_overlap(first: Path, second: Path) -> bool:
    """Lexical containment test.

    Deliberately does not follow symlinks: after a successful install the Claude
    skill links resolve onto the shared skill directories, and treating that as a
    write/write conflict would make every re-run fail.
    """
    first = Path(os.path.abspath(first))
    second = Path(os.path.abspath(second))
    return first == second or first in second.parents or second in first.parents


def import_path(workflow_md: Path, home: Path) -> str:
    try:
        return "~/" + workflow_md.relative_to(home).as_posix()
    except ValueError:
        return str(workflow_md)


def render(text: str, workflow_md: Path, home: Path) -> str:
    return (text.replace(TOKEN, import_path(workflow_md, home))
            .replace(DIR_TOKEN, str(workflow_md.parent)))


def unrendered(text: str) -> bool:
    return TOKEN in text or DIR_TOKEN in text


def read_block(path: Path) -> str:
    body = path.read_text(encoding="utf-8").strip("\n")
    return f"{BEGIN}\n{body}\n{END}\n"


def merged_entry_text(existing: str | None, block: str) -> str:
    """Return the entry file content with exactly one managed block."""
    if existing is None:
        return block
    if BEGIN in existing and END in existing:
        head, _, rest = existing.partition(BEGIN)
        _, _, tail = rest.partition(END)
        return f"{head.rstrip()}\n\n{block}{tail.lstrip()}".strip("\n") + "\n"
    body = block[len(BEGIN) : -len(END) - 1].strip("\n")
    kept = existing.replace(body, "").strip("\n")
    return (f"{kept}\n\n{block}" if kept else block).strip("\n") + "\n"


def merged_settings(existing: dict | None, reference: dict) -> dict:
    """Return the settings with the reference merged in, keeping every existing value.

    A top-level key the user already has is never changed. Under `hooks`, a
    reference hook group is appended to its event unless an equal group is there.
    """
    if existing is None:
        return copy.deepcopy(reference)
    merged = copy.deepcopy(existing)
    for key, value in reference.items():
        if key not in merged:
            merged[key] = copy.deepcopy(value)
    hooks = merged.get("hooks")
    if isinstance(hooks, dict):
        for event, groups in reference.get("hooks", {}).items():
            current = hooks.setdefault(event, [])
            for group in groups:
                if group not in current:
                    current.append(copy.deepcopy(group))
    return merged


def read_settings(path: Path) -> dict | None:
    """Return the parsed settings, or None when the file is not a JSON object."""
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return None
    return data if isinstance(data, dict) else None


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter
    )
    parser.add_argument(
        "--home",
        type=Path,
        default=Path.home(),
        help="Destination home directory (default: the current user's home).",
    )
    parser.add_argument("--workflow-dir", type=Path, default=None,
                        help="Shared workflow directory (default: <home>/.config/ai-workflow).")
    parser.add_argument("--shared-skills-dir", type=Path, default=None,
                        help="Shared skills directory (default: <home>/.agents/skills).")
    parser.add_argument("--claude-home", type=Path, default=None,
                        help="Claude Code configuration directory (default: <home>/.claude).")
    parser.add_argument("--gemini-home", type=Path, default=None,
                        help="Antigravity configuration root (default: <home>/.gemini).")
    parser.add_argument("--local-bin", type=Path, default=None,
                        help="User binary directory for helper scripts (default: <home>/.local/bin).")
    parser.add_argument("--upgrade", action="store_true",
                        help="Replace conflicting paths in place without creating backups.")
    parser.add_argument("--dry-run", action="store_true",
                        help="Report the planned changes and write nothing.")
    return parser.parse_args(argv)


def build_plan(args: argparse.Namespace) -> tuple[Plan, Path, dict[str, Path]]:
    home = args.home.expanduser().resolve(strict=False)
    dirs = {
        "workflow": (args.workflow_dir or home / ".config/ai-workflow"),
        "shared": (args.shared_skills_dir or home / ".agents/skills"),
        "claude": (args.claude_home or home / ".claude"),
        "gemini": (args.gemini_home or home / ".gemini"),
        "local_bin": (args.local_bin or home / ".local/bin"),
    }
    dirs = {key: path.expanduser().resolve(strict=False) for key, path in dirs.items()}
    workflow_md = dirs["workflow"] / "WORKFLOW.md"
    gemini_config = dirs["gemini"] / "config"

    plan = Plan(home, tuple(dirs.values()))

    plan.copies.append((REPO_ROOT / "ai-workflow/WORKFLOW.md", workflow_md, False))
    plan.copies.append((REPO_ROOT / "scripts/test_global_setup.py",
                        dirs["workflow"] / "test_global_setup.py", False))
    plan.copies.append((REPO_ROOT / "ai-workflow/pstack-compatibility.md",
                        dirs["workflow"] / "pstack-compatibility.md", False))

    plan.unwraps.extend((dirs["claude"] / "skills", gemini_config / "skills"))
    for name in SHARED_SKILLS:
        plan.trees.append((REPO_ROOT / "skills/shared" / name, dirs["shared"] / name))
        plan.links.append((dirs["claude"] / "skills" / name, dirs["shared"] / name))
        plan.links.append((gemini_config / "skills" / name, dirs["shared"] / name))

    for relative in RETIRED:
        plan.retire.append(dirs["claude"] / relative)

    plan.blocks.append((dirs["claude"] / "CLAUDE.md", REPO_ROOT / "entry/claude-CLAUDE.md"))

    for source in sorted((REPO_ROOT / "claude/hooks").glob("*.py")):
        plan.copies.append((source, dirs["claude"] / "hooks" / source.name, False))
    plan.copies.append((REPO_ROOT / "claude/statusline.sh", dirs["claude"] / "statusline.sh", False))
    plan.settings.append((dirs["claude"] / "settings.json", REPO_ROOT / "claude/settings.json"))

    plan.copies.append((REPO_ROOT / "entry/antigravity-AGENTS.md",
                        gemini_config / "AGENTS.md", True))
    plan.copies.append((REPO_ROOT / "antigravity/pstack-models.md",
                        gemini_config / "pstack-models.md", False))
    plan.settings.append((gemini_config / "hooks.json",
                          REPO_ROOT / "antigravity/hooks.json"))
    for source in sorted((REPO_ROOT / "antigravity/bin").iterdir()):
        if source.is_file() and source.name != ".DS_Store":
            plan.copies.append((source, dirs["local_bin"] / source.name, False))
    plan.links.append((dirs["gemini"] / "AGENTS.md", gemini_config / "AGENTS.md"))

    return plan, workflow_md, dirs


def check_safety(plan: Plan) -> list[str]:
    problems = []
    missing = [source for source in plan.sources() if not source.exists()]
    missing += [source for _, source in plan.blocks if not source.exists()]
    missing += [source for _, source in plan.settings if not source.exists()]
    for source in missing:
        problems.append(f"missing source: {source}")

    repo = REPO_ROOT.resolve(strict=False)
    for directory in plan.install_roots:
        resolved = directory.resolve(strict=False)
        if repo == resolved or resolved in repo.parents:
            problems.append(
                f"this repository lives inside an install directory: {repo} <-> {resolved}"
            )

    mutable = list(dict.fromkeys(plan.targets()))
    for source in plan.sources():
        for target in mutable:
            if paths_overlap(source, target):
                problems.append(f"source/write overlap: {source} <-> {target}")
    for index, first in enumerate(mutable):
        for second in mutable[index + 1 :]:
            if paths_overlap(first, second):
                problems.append(f"write/write overlap: {first} <-> {second}")
    return problems


def same_file(source: Path, target: Path, workflow_md: Path, home: Path,
              do_render: bool) -> bool:
    if not target.is_file() or target.is_symlink():
        return False
    wanted = source.read_text(encoding="utf-8")
    if do_render:
        wanted = render(wanted, workflow_md, home)
    try:
        return target.read_text(encoding="utf-8") == wanted
    except UnicodeDecodeError:
        return False


def same_tree(source: Path, target: Path) -> bool:
    if not target.is_dir() or target.is_symlink():
        return False
    left = {p.relative_to(source): p for p in source.rglob("*")
            if p.is_file() and p.name != ".DS_Store" and "__pycache__" not in p.parts}
    right = {p.relative_to(target): p for p in target.rglob("*")
             if p.is_file() and p.name != ".DS_Store" and "__pycache__" not in p.parts}
    if set(left) != set(right):
        return False
    return all(left[key].read_bytes() == right[key].read_bytes() for key in left)


def main(argv: list[str] | None = None) -> int:
    args = parse_args(argv)
    plan, workflow_md, dirs = build_plan(args)

    problems = check_safety(plan)
    if problems:
        print("Refusing to install; resolve these first:")
        for problem in problems:
            print(f"  - {problem}")
        return 2

    conflicts: list[tuple[Path, str]] = []
    reusable: set[Path] = set()

    for path in plan.unwraps:
        if path.is_symlink():
            conflicts.append((path, "legacy directory symlink: replaced with real directory"))

    for source, target, do_render in plan.copies:
        if not target.exists() and not target.is_symlink():
            continue
        if same_file(source, target, workflow_md, plan.home, do_render):
            reusable.add(target)
        else:
            conflicts.append((target, "file"))
    for source, target in plan.trees:
        if not target.exists() and not target.is_symlink():
            continue
        if same_tree(source, target):
            reusable.add(target)
        else:
            conflicts.append((target, "skill directory"))
    for link, target in plan.links:
        if any(parent.is_symlink() for parent in plan.unwraps if parent in link.parents):
            continue
        if not link.exists() and not link.is_symlink():
            continue
        if link.is_symlink() and link.resolve(strict=False) == target.resolve(strict=False):
            reusable.add(link)
        elif link.is_symlink():
            conflicts.append((link, "symlink pointing elsewhere"))
        else:
            conflicts.append((link, "existing path where a symlink belongs"))
    for path in plan.retire:
        if path.exists() or path.is_symlink():
            conflicts.append((path, "retired: removed, not replaced"))

    for entry, block_source in plan.blocks:
        if not entry.exists():
            continue
        wanted = merged_entry_text(entry.read_text(encoding="utf-8"),
                                   render(read_block(block_source), workflow_md, plan.home))
        if entry.read_text(encoding="utf-8") == wanted:
            reusable.add(entry)
        else:
            conflicts.append((entry, "entry instructions"))

    for target, source in plan.settings:
        if not target.exists():
            continue
        existing = read_settings(target)
        if existing is None:
            print(f"Refusing to install; {target} is not a JSON object. Fix it first.")
            return 2
        if merged_settings(existing, read_settings(source)) == existing:
            reusable.add(target)
        else:
            conflicts.append((target, "settings: keys added, existing values kept"))

    if args.dry_run:
        print(f"Dry run against home {args.home}")
        print(f"  WORKFLOW.md -> {workflow_md}")
        for path, kind in conflicts:
            verb = "REMOVE " if kind.startswith("retired") else "REPLACE"
            print(f"  {verb}  {path}  ({kind})")
        for path in sorted(set(plan.targets()) - reusable - {p for p, _ in conflicts} - set(plan.retire)):
            print(f"  CREATE   {path}")
        for path in sorted(reusable):
            print(f"  UNCHANGED {path}")
        if conflicts and not args.upgrade:
            print()
            print("Every REPLACE/REMOVE above needs --upgrade (replaces in place, no backups).")
        return 0

    if conflicts and not args.upgrade:
        print("Refusing to overwrite existing paths:")
        for path, kind in conflicts:
            print(f"  - {path}  ({kind})")
        print()
        print("Rerun with --upgrade to replace them in place (no backups),")
        print("or inspect them first with --dry-run.")
        return 1

    def remove_path(path: Path) -> None:
        if path.is_symlink() or path.is_file():
            path.unlink()
        elif path.is_dir():
            shutil.rmtree(path)

    preserved_links: list[tuple[Path, Path]] = []
    planned_links = {link for link, _ in plan.links}
    for path in plan.unwraps:
        if path.is_symlink():
            target_dir = path.resolve(strict=False)
            if target_dir.is_dir():
                for entry in sorted(target_dir.iterdir()):
                    if entry.is_dir() and not entry.name.startswith("."):
                        link = path / entry.name
                        if link not in planned_links:
                            preserved_links.append((link, entry))

    merged_paths = {entry for entry, _ in plan.blocks} | {target for target, _ in plan.settings}
    for path, _ in conflicts:
        if path in merged_paths:
            continue
        remove_path(path)
        print(f"Removed {path}")

    for source, target, do_render in plan.copies:
        if target in reusable:
            continue
        target.parent.mkdir(parents=True, exist_ok=True)
        text = source.read_text(encoding="utf-8")
        target.write_text(render(text, workflow_md, plan.home) if do_render else text,
                          encoding="utf-8")
        shutil.copystat(source, target)
        print(f"Installed {target}")

    for source, target in plan.trees:
        if target in reusable:
            continue
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copytree(source, target, ignore=IGNORE)
        print(f"Installed {target}")

    for link, target in plan.links + preserved_links:
        if link in reusable:
            continue
        link.parent.mkdir(parents=True, exist_ok=True)
        link.symlink_to(target, target_is_directory=target.is_dir())
        print(f"Linked {link} -> {target}")

    for entry, block_source in plan.blocks:
        if entry in reusable:
            continue
        entry.parent.mkdir(parents=True, exist_ok=True)
        existing = entry.read_text(encoding="utf-8") if entry.exists() else None
        block = render(read_block(block_source), workflow_md, plan.home)
        entry.write_text(merged_entry_text(existing, block), encoding="utf-8")
        print(f"Merged managed block into {entry}")

    for target, source in plan.settings:
        if target in reusable:
            continue
        target.parent.mkdir(parents=True, exist_ok=True)
        existing = read_settings(target) if target.exists() else None
        merged = merged_settings(existing, read_settings(source))
        target.write_text(json.dumps(merged, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
        print(f"Merged reference settings into {target}")

    stale = []
    for source, target, do_render in plan.copies:
        if do_render and unrendered(target.read_text(encoding="utf-8")):
            stale.append(target)
    for entry, _ in plan.blocks:
        if unrendered(entry.read_text(encoding="utf-8")):
            stale.append(entry)
    if stale:
        print("Unrendered placeholders remain in:")
        for path in stale:
            print(f"  - {path}")
        return 3

    validator = shlex.join([sys.executable or "python3",
                            str(dirs["workflow"] / "test_global_setup.py"),
                            "--home", str(args.home.expanduser().resolve(strict=False)), "-v"])
    print()
    print(f"Shared workflow: {workflow_md}")
    print(f"Shared skills:   {dirs['shared']}  (Claude reads them through symlinks)")
    print("Next:")
    print(f"  1. Validate with: {validator}")
    print("  2. Start a new Claude Code session; it reads instructions and skills")
    print("     at session start.")
    print("  3. In a fresh session, ask it to list the instruction and")
    print("     skill paths it actually loaded. File checks cannot prove that.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
