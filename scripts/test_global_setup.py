"""Read-only checks for the installed personal AI configuration.

Independent of any repository: it inspects an installed home, not a checkout.
Pass --home to check a relocated or test installation, and --repo to also
confirm the installation still matches this repository's sources.

    python3 test_global_setup.py -v
    python3 test_global_setup.py --home /tmp/testhome --repo . -v

These checks prove files and links are in place. They cannot prove a tool
actually loaded them; do the fresh-session checks in README.md as well.
"""

import argparse
import hashlib
import json
from pathlib import Path
import os
import re
import subprocess
import sys
import tempfile
import time
import unittest

import yaml

VENDORED_SKILLS = ('test-driven-development', 'diagnosing-bugs', 'grill-me', 'deslopify',
                   'junior-to-senior', 'last-20-percent', 'handoff',
                   'improve-codebase-architecture')
# Skills written here have no upstream, so no UPSTREAM.md, LICENSE, or digest.
OWN_SKILLS = ('boss-mode',)
SHARED_SKILLS = VENDORED_SKILLS + OWN_SKILLS
# Skills added on the machine itself; install.py does not ship them.
LOCAL_VENDORED_SKILLS = ('content-strategy', 'copy-editing', 'copywriting',
                         'differential-review', 'remotion-best-practices', 'social',
                         'supabase-postgres-best-practices')
LOCAL_SKILLS = LOCAL_VENDORED_SKILLS + ('creator-video-ffmpeg',)
RETIRED_PATHS = ('.claude/skills/goal', '.claude/agents/fresh-reviewer.md',
                 '.claude/agents/haiku-worker.md', '.claude/agents/sonnet-worker.md',
                 '.codex', '.orca', '.claude/skills/orca-cli', '.claude/skills/orca-computer-use',
                 '.claude/skills/orchestration', '.agents/.orca-skill-digests')
TOKEN = '{{WORKFLOW_MD}}'
DIR_TOKEN = '{{WORKFLOW_DIR}}'

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument('--home', type=Path, default=Path.home(),
                    help='Installed home directory to check (default: this user).')
parser.add_argument('--repo', type=Path, default=None,
                    help='Repository checkout to compare the installation against.')
args, unittest_args = parser.parse_known_args()
ROOT = args.home.expanduser().resolve()
REPO = args.repo.expanduser().resolve() if args.repo else None
SHARED = ROOT / '.agents/skills'
WORKFLOW = ROOT / '.config/ai-workflow/WORKFLOW.md'
ENTRY = ROOT / '.claude/CLAUDE.md'
SETTINGS = ROOT / '.claude/settings.json'
HOOKS = ROOT / '.claude/hooks'
PSTACK_HOOK = HOOKS / 'pstack-user-only.py'
STATUSLINE = ROOT / '.claude/statusline.sh'
GEMINI = ROOT / '.gemini'
GEMINI_CONFIG = GEMINI / 'config'
AGY_ENTRY = GEMINI_CONFIG / 'AGENTS.md'
AGY_IDE_ENTRY = GEMINI / 'AGENTS.md'
AGY_SKILLS = GEMINI_CONFIG / 'skills'
AGY_HOOKS = GEMINI_CONFIG / 'hooks.json'
AGY_MODELS = GEMINI_CONFIG / 'pstack-models.md'
LOCAL_BIN = ROOT / '.local/bin'
AGY_SCRIPTS = ('pstack-panel', 'pstack-agy-update')
# The entry file imports the workflow in the `~/` form Claude Code and Antigravity document.
WORKFLOW_IMPORT = '~/' + WORKFLOW.relative_to(ROOT).as_posix()


# A fresh install has none of the local skills. Once any trace of one exists, all are required.
HAS_LOCAL_SKILLS = any(os.path.lexists(directory / name) for name in LOCAL_SKILLS
                       for directory in (SHARED, ROOT / '.claude/skills', AGY_SKILLS))
INSTALLED_VENDORED = VENDORED_SKILLS + (LOCAL_VENDORED_SKILLS if HAS_LOCAL_SKILLS else ())
INSTALLED_SKILLS = SHARED_SKILLS + (LOCAL_SKILLS if HAS_LOCAL_SKILLS else ())


def frontmatter(path: Path) -> dict:
    return yaml.safe_load(path.read_text(encoding='utf-8').split('---', 2)[1])


class GlobalSetupTests(unittest.TestCase):
    def test_maintenance_commands_do_not_require_broken_environment(self):
        for name in INSTALLED_VENDORED:
            path = SHARED / name / 'UPSTREAM.md'
            with self.subTest(skill=name):
                self.assertNotIn('~/.config/ai-workflow/.venv/bin/python ',
                                 path.read_text(encoding='utf-8'))

    def test_shared_workflow_is_reachable_from_the_entry_file(self):
        self.assertTrue(WORKFLOW.is_file(), f'missing {WORKFLOW}')
        self.assertIn(f'\n@{WORKFLOW_IMPORT}\n', ENTRY.read_text(encoding='utf-8') + '\n',
                      'entry file does not point at the shared workflow')

    def test_no_unrendered_placeholders(self):
        text = ENTRY.read_text(encoding='utf-8')
        for token in (TOKEN, DIR_TOKEN):
            self.assertNotIn(token, text, 'install.py did not render the workflow path here')

    def test_shared_skill_metadata_and_local_references(self):
        for name in INSTALLED_SKILLS:
            path = SHARED / name / 'SKILL.md'
            with self.subTest(skill=name):
                content = path.read_text(encoding='utf-8')
                metadata = yaml.safe_load(content.split('---', 2)[1])
                self.assertEqual(metadata['name'], name)
                self.assertTrue(metadata['description'])
                for target in re.findall(r'\[[^\]]*\]\(([^)]+)\)', content):
                    if not target.startswith(('http:', 'https:', '#')):
                        self.assertTrue((path.parent / target.split('#')[0]).exists(), target)

    def test_claude_skill_links(self):
        for name in INSTALLED_SKILLS:
            path = ROOT / '.claude/skills' / name
            with self.subTest(skill=name):
                self.assertTrue(path.is_symlink(),
                                'Claude must read the shared skill, not a copy of it')
                self.assertEqual(path.resolve(strict=True), (SHARED / name).resolve(strict=True))

    def test_explicit_only_skills(self):
        for name in ('handoff', 'improve-codebase-architecture', 'boss-mode'):
            with self.subTest(skill=name):
                directory = SHARED / name
                self.assertIs(frontmatter(directory / 'SKILL.md')['disable-model-invocation'], True)

    def test_retired_definitions_are_gone(self):
        """A skill or role this setup no longer ships must not linger and be offered."""
        for relative in RETIRED_PATHS:
            path = ROOT / relative
            with self.subTest(path=relative):
                self.assertFalse(path.exists() or path.is_symlink(),
                                 f'retired definition still installed: {path}')

    def test_pstack_hook_is_wired_and_blocks(self):
        """pstack skills stay user-invoked: settings call the hook, and the hook blocks."""
        settings = json.loads(SETTINGS.read_text(encoding='utf-8'))
        commands = [hook.get('command', '')
                    for group in settings.get('hooks', {}).get('PreToolUse', [])
                    if group.get('matcher') == 'Skill'
                    for hook in group.get('hooks', [])]
        self.assertTrue(any(PSTACK_HOOK.name in command for command in commands),
                        'settings.json has no PreToolUse Skill hook for pstack')
        self.assertTrue(PSTACK_HOOK.is_file(), f'missing {PSTACK_HOOK}')

        def run(skill: str, transcript: str) -> int:
            with tempfile.NamedTemporaryFile('w', suffix='.jsonl', encoding='utf-8') as file:
                file.write(transcript)
                file.flush()
                call = {'tool_input': {'skill': skill}, 'transcript_path': file.name}
                return subprocess.run([sys.executable, '-I', str(PSTACK_HOOK)],
                                      input=json.dumps(call), text=True,
                                      capture_output=True, timeout=10).returncode

        typed = json.dumps({'type': 'user', 'message': {
            'content': '<command-name>/pstack:bro</command-name>'}}) + '\n'
        mentioned = json.dumps({'type': 'user', 'message': {
            'content': 'please use <command-name>/pstack:bro</command-name>'}}) + '\n'
        self.assertEqual(run('deslopify', ''), 0, 'other skills must not be blocked')
        self.assertEqual(run('pstack:how', ''), 2, 'pstack must be blocked before a typed command')
        self.assertEqual(run('pstack:how', mentioned), 2, 'a mention is not a typed command')
        self.assertEqual(run('pstack:how', typed), 0, 'a typed command must unlock pstack')
        boss = json.dumps({'type': 'user', 'message': {
            'content': '<command-name>/boss-mode</command-name>'}}) + '\n'
        bossy = json.dumps({'type': 'user', 'message': {
            'content': '<command-name>/boss-modest</command-name>'}}) + '\n'
        self.assertEqual(run('pstack:poteto-mode', boss), 0, '/boss-mode must unlock pstack')
        self.assertEqual(run('pstack:how', bossy), 2, 'only the exact /boss-mode unlocks')

    def test_pstack_hook_waits_for_a_late_transcript(self):
        """Claude Code can write the typed command just after the hook starts."""
        typed = json.dumps({'type': 'user', 'message': {
            'content': '<command-name>/boss-mode</command-name>'}}) + '\n'
        with tempfile.NamedTemporaryFile('w', suffix='.jsonl', encoding='utf-8') as file:
            call = {'tool_input': {'skill': 'pstack:poteto-mode'}, 'transcript_path': file.name}
            hook = subprocess.Popen([sys.executable, '-I', str(PSTACK_HOOK)], text=True,
                                    stdin=subprocess.PIPE, stderr=subprocess.PIPE)
            hook.stdin.write(json.dumps(call))
            hook.stdin.close()
            hook.stdin = None
            time.sleep(0.3)
            file.write(typed)
            file.flush()
            _, errors = hook.communicate(timeout=10)
        self.assertEqual(hook.returncode, 0, errors)

    def test_status_line_script_runs(self):
        """The script settings.json falls back to must be executable and print a line."""
        self.assertTrue(STATUSLINE.is_file(), f'missing {STATUSLINE}')
        self.assertTrue(os.access(STATUSLINE, os.X_OK), 'statusline.sh is not executable')
        sample = {'model': {'display_name': 'Opus'},
                  'context_window': {'used_percentage': 42}}
        result = subprocess.run([str(STATUSLINE)], input=json.dumps(sample), text=True,
                                capture_output=True, timeout=10)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn('ctx', result.stdout)

    def test_antigravity_entry_and_links(self):
        self.assertTrue(AGY_ENTRY.is_file(), f'missing {AGY_ENTRY}')
        text = AGY_ENTRY.read_text(encoding='utf-8')
        for token in (TOKEN, DIR_TOKEN):
            self.assertNotIn(token, text, 'install.py did not render the workflow path here')
        self.assertIn(f'@[Personal working agreements]({WORKFLOW_IMPORT})', text,
                      'Antigravity AGENTS.md does not include the shared workflow')
        self.assertTrue(AGY_IDE_ENTRY.is_symlink(),
                        '~/.gemini/AGENTS.md must symlink to ~/.gemini/config/AGENTS.md for IDE')
        self.assertEqual(AGY_IDE_ENTRY.resolve(strict=True), AGY_ENTRY.resolve(strict=True))
        self.assertTrue(AGY_SKILLS.is_dir() and not AGY_SKILLS.is_symlink(),
                        '~/.gemini/config/skills must be a real directory so AGY-only skills stay separate')
        for name in INSTALLED_SKILLS:
            path = AGY_SKILLS / name
            with self.subTest(agy_skill=name):
                self.assertTrue(path.is_symlink(),
                                'Antigravity IDE must read each shared skill via symlink')
                self.assertEqual(path.resolve(strict=True), (SHARED / name).resolve(strict=True))

    def test_antigravity_pstack_config_and_scripts(self):
        self.assertTrue(AGY_HOOKS.is_file(), f'missing {AGY_HOOKS}')
        hooks = json.loads(AGY_HOOKS.read_text(encoding='utf-8'))
        commands = [item.get('command', '')
                    for item in hooks.get('pstack-update', {}).get('SessionStart', [])]
        self.assertTrue(any('pstack-agy-update' in command for command in commands),
                        'hooks.json has no SessionStart hook for pstack-agy-update')
        self.assertTrue(AGY_MODELS.is_file(), f'missing {AGY_MODELS}')
        self.assertIn('session hook: off', AGY_MODELS.read_text(encoding='utf-8'))
        for name in AGY_SCRIPTS:
            path = LOCAL_BIN / name
            with self.subTest(script=name):
                self.assertTrue(path.is_file(), f'missing {path}')
                self.assertTrue(os.access(path, os.X_OK), f'{name} is not executable')

    def test_installed_provenance_digests(self):
        for name in INSTALLED_VENDORED:
            directory = SHARED / name
            provenance = (directory / 'UPSTREAM.md').read_text(encoding='utf-8')
            match = re.search(r'(?:Installed|Packaged) `SKILL\.md` SHA-256: `([a-f0-9]{64})`',
                              provenance)
            with self.subTest(skill=name):
                self.assertIsNotNone(match, 'Missing installed digest')
                self.assertEqual(match[1],
                                 hashlib.sha256((directory / 'SKILL.md').read_bytes()).hexdigest())
                self.assertTrue(any((directory / file).is_file()
                                    for file in ('LICENSE', 'LICENSE.md')), 'missing license')


@unittest.skipIf(REPO is None, 'pass --repo to compare the installation with its sources')
class RepositoryParityTests(unittest.TestCase):
    """The installation still matches the repository it came from."""

    def rendered(self, relative: str) -> str:
        return ((REPO / relative).read_text(encoding='utf-8')
                .replace(TOKEN, WORKFLOW_IMPORT).replace(DIR_TOKEN, str(WORKFLOW.parent)))

    def test_shared_skills_match_repository(self):
        for name in SHARED_SKILLS:
            source = REPO / 'skills/shared' / name
            with self.subTest(skill=name):
                for path in sorted(source.rglob('*')):
                    if not path.is_file() or path.name == '.DS_Store':
                        continue
                    installed = SHARED / name / path.relative_to(source)
                    self.assertTrue(installed.is_file(), installed)
                    self.assertEqual(installed.read_bytes(), path.read_bytes())

    def test_rendered_files_match_repository(self):
        pairs = [('ai-workflow/WORKFLOW.md', '.config/ai-workflow/WORKFLOW.md'),
                 ('ai-workflow/pstack-compatibility.md',
                  '.config/ai-workflow/pstack-compatibility.md')]
        for source, installed in pairs:
            with self.subTest(file=installed):
                self.assertEqual((ROOT / installed).read_text(encoding='utf-8'),
                                 self.rendered(source))

    def test_entry_block_present(self):
        body = self.rendered('entry/claude-CLAUDE.md').strip('\n')
        self.assertIn(body, ENTRY.read_text(encoding='utf-8'))


    def test_claude_scripts_match_repository(self):
        sources = sorted((REPO / 'claude/hooks').glob('*.py'))
        self.assertTrue(sources, 'repository ships no hook scripts')
        pairs = [(source, HOOKS / source.name) for source in sources]
        pairs.append((REPO / 'claude/statusline.sh', STATUSLINE))
        for source, installed in pairs:
            with self.subTest(script=source.name):
                self.assertEqual(installed.read_bytes(), source.read_bytes())

    def test_settings_contain_repository_reference(self):
        """The installer adds missing keys and hook groups and never changes a value."""
        reference = json.loads((REPO / 'claude/settings.json').read_text(encoding='utf-8'))
        settings = json.loads(SETTINGS.read_text(encoding='utf-8'))
        for key in reference:
            with self.subTest(key=key):
                self.assertIn(key, settings)
        for event, groups in reference.get('hooks', {}).items():
            for group in groups:
                with self.subTest(event=event, matcher=group.get('matcher')):
                    self.assertIn(group, settings.get('hooks', {}).get(event, []))

    def test_antigravity_files_match_repository(self):
        self.assertEqual(AGY_ENTRY.read_text(encoding='utf-8'),
                         self.rendered('entry/antigravity-AGENTS.md'))
        self.assertEqual(AGY_MODELS.read_bytes(),
                         (REPO / 'antigravity/pstack-models.md').read_bytes())
        for name in AGY_SCRIPTS:
            with self.subTest(script=name):
                self.assertEqual((LOCAL_BIN / name).read_bytes(),
                                 (REPO / 'antigravity/bin' / name).read_bytes())
        reference = json.loads((REPO / 'antigravity/hooks.json').read_text(encoding='utf-8'))
        installed = json.loads(AGY_HOOKS.read_text(encoding='utf-8'))
        for key in reference:
            with self.subTest(hook=key):
                self.assertIn(key, installed)


if __name__ == '__main__':
    unittest.main(argv=['test_global_setup.py', *unittest_args])
