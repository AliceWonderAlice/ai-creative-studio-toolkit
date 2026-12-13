"""Local, deterministic creative production tools. Python 3.10+."""
import argparse
import json
import sys
from datetime import datetime, timezone
from pathlib import Path


def read_json(path):
    return json.loads(Path(path).read_text(encoding='utf-8'))


def nonempty(value, label):
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f'{label} must be non-empty text')
    return value.strip()


def validate(project):
    if not isinstance(project, dict):
        raise ValueError('project must be an object')
    nonempty(project.get('name'), 'name')
    identity = project.get('identity')
    if not isinstance(identity, dict) or not identity:
        raise ValueError('identity must be a non-empty object')
    for key, value in identity.items():
        nonempty(key, 'identity key')
        nonempty(value, f'identity.{key}')
    scene = project.get('scene', {})
    if not isinstance(scene, dict):
        raise ValueError('scene must be an object')
    for key, value in scene.items():
        nonempty(key, 'scene key')
        nonempty(value, f'scene.{key}')
        if key.casefold() in {k.casefold() for k in identity}:
            raise ValueError(f'scene cannot redefine locked identity field: {key}')
    refs = project.get('references', [])
    if not isinstance(refs, list):
        raise ValueError('references must be an array')
    seen = set()
    for ref in refs:
        if not isinstance(ref, dict):
            raise ValueError('each reference must be an object')
        rid = nonempty(ref.get('id'), 'reference.id')
        if rid in seen:
            raise ValueError(f'duplicate reference: {rid}')
        seen.add(rid)
        nonempty(ref.get('scope'), 'reference.scope')
        rank = ref.get('priority')
        if type(rank) is not int or rank < 1:
            raise ValueError('reference priority must be a positive integer')
    return project


def compile_prompt(project):
    validate(project)
    lines = [f"PROJECT: {project['name']}", '', 'LOCKED IDENTITY (do not alter):']
    lines += [f'- {k}: {v}' for k, v in project['identity'].items()]
    lines += ['', 'REFERENCE HIERARCHY (lowest number = highest priority):']
    lines += [f"- {r['priority']}. {r['id']}: {r['scope']}" for r in sorted(project.get('references', []), key=lambda r: r['priority'])]
    lines += ['', 'SCENE (temporary attributes):']
    lines += [f'- {k}: {v}' for k, v in project.get('scene', {}).items()]
    return '\n'.join(lines) + '\n'


def compare_identity(approved, candidate):
    validate(approved)
    validate(candidate)
    old, new = approved['identity'], candidate['identity']
    return {k: {'approved': old.get(k), 'candidate': new.get(k)} for k in sorted(old.keys() | new.keys()) if old.get(k) != new.get(k)}


def append_log(path, shot, model, status, notes=''):
    for k, v in [('shot', shot), ('model', model), ('status', status)]:
        nonempty(v, k)
    if status not in {'planned', 'generated', 'accepted', 'rejected'}:
        raise ValueError('unsupported status')
    if not isinstance(notes, str):
        raise ValueError('notes must be text')
    entry = {'timestamp': datetime.now(timezone.utc).isoformat(), 'shot': shot, 'model': model, 'status': status, 'notes': notes}
    with Path(path).open('a', encoding='utf-8') as out:
        out.write(json.dumps(entry, ensure_ascii=False) + '\n')
    return entry


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest='command', required=True)
    for name in ('validate', 'compile'):
        sub.add_parser(name).add_argument('project')
    diff = sub.add_parser('compare')
    diff.add_argument('approved')
    diff.add_argument('candidate')
    log = sub.add_parser('log')
    log.add_argument('path')
    log.add_argument('--shot', required=True)
    log.add_argument('--model', required=True)
    log.add_argument('--status', required=True, choices=['planned', 'generated', 'accepted', 'rejected'])
    log.add_argument('--notes', default='')
    args = parser.parse_args(argv)
    try:
        if args.command == 'validate':
            validate(read_json(args.project)); print('Valid project')
        elif args.command == 'compile':
            print(compile_prompt(read_json(args.project)), end='')
        elif args.command == 'compare':
            changes = compare_identity(read_json(args.approved), read_json(args.candidate))
            print(json.dumps(changes, ensure_ascii=False, indent=2))
            return int(bool(changes))
        else:
            print(json.dumps(append_log(args.path, args.shot, args.model, args.status, args.notes), ensure_ascii=False))
    except (ValueError, OSError) as error:
        print(f'Error: {error}', file=sys.stderr)
        return 2
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
