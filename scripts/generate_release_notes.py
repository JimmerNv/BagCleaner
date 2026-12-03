#!/usr/bin/env python3
"""Generate complete, version-scoped release notes for GitHub and CurseForge.

Includes all commit subjects and their full bodies, *regardless* of
Conventional Commit type, plus the release entry from BagCleaner/CHANGELOG.md.
Uses only the Python standard library and local Git history.
"""
from __future__ import annotations

import argparse
import re
import subprocess
import sys
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SECTION_NAMES = {
    'feat': 'Features',
    'fix': 'Bug Fixes',
    'perf': 'Performance',
    'security': 'Security',
    'revert': 'Reverts',
    'docs': 'Documentation',
    'refactor': 'Refactoring',
    'test': 'Tests',
    'ci': 'CI and Release Automation',
    'build': 'Build and Packaging',
    'style': 'Formatting',
    'chore': 'Maintenance',
    'other': 'Other Changes',
}
TYPE_RE = re.compile(r'^([a-z]+)(?:\([^)]+\))?!?:\s+', re.IGNORECASE)
HEADING_RE = re.compile(r'^(#{1,6})\s+(.+)$')
TAG_RE = re.compile(r'^v\d+\.\d+\.\d+(?:-[0-9a-zA-Z.-]+)?$')


def git(*args: str, allow_failure: bool = False) -> str:
    result = subprocess.run(
        ['git', *args], cwd=ROOT, capture_output=True, text=True, encoding='utf-8',
        errors='replace', check=False,
    )
    if result.returncode:
        if allow_failure:
            return ''
        raise ValueError(f"git {' '.join(args)} failed: {result.stderr.strip()}")
    return result.stdout


def previous_tag(tag: str) -> str | None:
    # The parent is deliberately used: git describe(tag) would find the tag itself.
    found = git('describe', '--tags', '--abbrev=0', '--match', 'v[0-9]*',
                f'{tag}^', allow_failure=True).strip()
    return found or None


def version_section(changelog: str, tag: str) -> str:
    """Return this version's CHANGELOG.md section, not the entire historical file."""
    version = re.escape(tag.removeprefix('v'))
    target = re.compile(rf'^\[?v?{version}\]?(?:\s|$|[-–—(:])', re.IGNORECASE)
    lines = changelog.splitlines()
    start = end = level = None
    for n, line in enumerate(lines):
        heading = HEADING_RE.match(line)
        if not heading:
            continue
        if start is None:
            if target.match(heading.group(2).strip()):
                start, level = n, len(heading.group(1))
        elif len(heading.group(1)) <= level:
            end = n
            break
    if start is None:
        return ''
    return '\n'.join(lines[start:end]).strip()


def changelog_changes(previous: str, tag: str, already_included: str = '') -> str:
    """List all changed changelog lines that are not in the included version entry.

    This also covers historical changelog corrections made in the same release.
    """
    diff = git('diff', '--no-ext-diff', '--no-color', '--unified=0',
               f'{previous}..{tag}', '--', 'BagCleaner/CHANGELOG.md')
    included = set(already_included.splitlines())
    changes = []
    for line in diff.splitlines():
        if line.startswith(('+++', '---')):
            continue
        if line.startswith('+'):
            value = line[1:]
            if value.strip() and value not in included:
                changes.append(f'- Added: {value}')
        elif line.startswith('-'):
            value = line[1:]
            if value.strip():
                changes.append(f'- Removed: {value}')
    return '\n'.join(changes)


def commits_since(tag: str, previous: str | None) -> list[tuple[str, str, str]]:
    revision_range = f'{previous}..{tag}' if previous else tag
    raw = git('log', '--reverse',
              '--format=%H%x00%s%x00%b%x1e', revision_range)
    commits = []
    for record in raw.split('\x1e'):
        record = record.strip('\r\n')
        if not record:
            continue
        fields = record.split('\x00', 2)
        if len(fields) != 3:
            raise ValueError('Malformed git log record')
        sha, subject, body = fields
        commits.append((sha.strip(), subject.strip(), body.strip()))
    return commits


def generate(tag: str, previous: str | None = None) -> str:
    if not TAG_RE.fullmatch(tag):
        raise ValueError(f'Unsupported tag: {tag}')
    git('rev-parse', '--verify', f'refs/tags/{tag}^{{commit}}')
    if previous is None:
        previous = previous_tag(tag)
    elif previous:
        git('rev-parse', '--verify', f'refs/tags/{previous}^{{commit}}')
    groups: dict[str, list[tuple[str, str, str]]] = defaultdict(list)
    all_commits = commits_since(tag, previous)
    for sha, subject, body in all_commits:
        match = TYPE_RE.match(subject)
        group = (match.group(1).lower() if match else 'other')
        if group not in SECTION_NAMES:
            group = 'other'
        groups[group].append((sha, subject, body))

    lines = [f'# BagCleaner {tag} – WoW Forever', '']
    changelog = git('show', f'{tag}:BagCleaner/CHANGELOG.md', allow_failure=True)
    current_section = version_section(changelog, tag) if changelog else ''
    if current_section:
        lines.extend(['## Entries from CHANGELOG.md', '', current_section, ''])
    if previous:
        changes = changelog_changes(previous, tag, current_section)
        if changes:
            heading = ('## Additional CHANGELOG.md Edits' if current_section
                       else '## Changes to CHANGELOG.md')
            lines.extend([heading, '', changes, ''])

    lines.extend([f'## Complete Commit History ({previous or "initial"} → {tag})', ''])
    if not all_commits:
        lines.extend(['No new non-merge commits recorded for this release.', ''])
    else:
        # Every type, including tests/docs/CI/refactor/chore, is retained.
        for kind, heading in SECTION_NAMES.items():
            entries = groups.get(kind, [])
            if not entries:
                continue
            lines.extend([f'### {heading}', ''])
            for sha, subject, body in entries:
                lines.extend([f'**{subject}** (`{sha[:12]}`)', ''])
                if body:
                    lines.extend([body, ''])
    return '\n'.join(lines).rstrip() + '\n'


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--tag', required=True, help='Release tag, e.g. v1.4.12')
    parser.add_argument('--previous-tag', default=None,
                        help='Override previous tag (primarily for reproducible checks)')
    parser.add_argument('--output', default='dist/release-notes.md')
    args = parser.parse_args()
    try:
        result = generate(args.tag, args.previous_tag)
        output = Path(args.output)
        if not output.is_absolute():
            output = ROOT / output
        output.parent.mkdir(parents=True, exist_ok=True)
        output.write_text(result, encoding='utf-8')
        print(f'Release notes: {output} ({len(result)} characters)')
        print(result)
    except (ValueError, OSError) as exc:
        print(f'Release notes failed: {exc}', file=sys.stderr)
        return 1
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
