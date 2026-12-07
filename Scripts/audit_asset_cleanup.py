"""Read-only cleanup inventory; run with UE's PythonScript commandlet.

Candidates are not deletion approvals: dynamic paths, future use and editor-only
workflows still require review. Never loads, saves, moves or deletes assets.
"""
import collections
import json
import re
from pathlib import Path
import unreal as u

root = Path(u.Paths.project_dir()).resolve()
registry = u.AssetRegistryHelpers.get_asset_registry()
registry.search_all_assets(True)
options = u.AssetRegistryDependencyOptions(
    include_hard_package_references=True, include_soft_package_references=True,
    include_searchable_names=True, include_soft_management_references=True,
    include_hard_management_references=True)
assets = registry.get_assets_by_path('/Game', recursive=True)
packages = {str(a.package_name) for a in assets}
classes = {str(a.package_name): str(a.asset_class_path.asset_name) for a in assets}
deps = {p: {str(d) for d in (registry.get_dependencies(p, options) or [])}
        for p in packages}
vendor = ('/Game/Asset/', '/Game/ParagonMinions/', '/Game/ParagonGreystone/')
# Keep every project-owned asset, including labs and alternate maps, as a root.
roots = {p for p in packages if not p.startswith(vendor)}
text_refs = collections.defaultdict(list)
runtime_text_roots = set()
for folder in ('Source', 'Config', 'Scripts'):
    for file in (root / folder).rglob('*'):
        if file.suffix.lower() not in ('.cpp', '.h', '.ini', '.py', '.json', '.ps1'):
            continue
        if file.name == 'audit_asset_cleanup.py':
            continue
        for match in re.finditer(r'/Game/[A-Za-z0-9_/\-]+', file.read_text(encoding='utf-8', errors='replace')):
            path = match.group()
            # Directory literals may be dynamically combined; conservatively keep descendants.
            for package in ([path] if path in packages else [p for p in packages if p.startswith(path.rstrip('/') + '/')]):
                text_refs[package].append(str(file.relative_to(root)))
                if folder == 'Config' or (folder == 'Source' and 'UmbraEditorTools' not in file.parts):
                    runtime_text_roots.add(package)
roots.update(runtime_text_roots)
reachable = set()
pending = list(roots)
while pending:
    p = pending.pop()
    if p in reachable:
        continue
    reachable.add(p)
    pending.extend(deps.get(p, set()) - reachable)
reverse = collections.defaultdict(set)
for p, references in deps.items():
    for dep in references:
        reverse[dep].add(p)
rows = []
for p in sorted(packages):
    file = root / 'Content' / (p[len('/Game/'):] + ('.umap' if classes[p] == 'World' else '.uasset'))
    rows.append(dict(package=p, asset_class=classes[p], bytes=file.stat().st_size if file.exists() else 0,
                     candidate=p.startswith(vendor) and p not in reachable,
                     text_sources=sorted(set(text_refs[p])), referencers=sorted(reverse[p])))
groups = collections.defaultdict(lambda: dict(count=0, bytes=0, candidate_count=0, candidate_bytes=0))
for row in rows:
    p = row['package']
    key = '/'.join(p.split('/')[:4]) if p.startswith('/Game/Asset/') else '/'.join(p.split('/')[:3])
    if p.startswith('/Game/ParagonMinions/Characters/Minions/'):
        key = '/'.join(p.split('/')[:6])
    g = groups[key]
    g['count'] += 1
    g['bytes'] += row['bytes']
    if row['candidate']:
        g['candidate_count'] += 1
        g['candidate_bytes'] += row['bytes']
out = root / 'Saved' / 'AssetCleanup'
out.mkdir(parents=True, exist_ok=True)
report = dict(date='2026-11-23', method='All project-owned assets and runtime Source/Config literal paths are roots; recursive hard/soft/searchable/management dependencies retained. Scripts and UmbraEditorTools references are reported separately and do not establish runtime use.',
              limitations=['Registry reachability is not proof of no dynamic use.', 'All project-owned assets retained, including prototype/test content.', 'No load, Blueprint compile, PIE or deletion validation performed.', 'Bytes are local package sizes, not cooked size or Git LFS storage savings.'],
              packages=len(packages), roots=len(roots), reachable=len(packages & reachable), groups=dict(sorted(groups.items())), assets=rows)
(out / 'audit.json').write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding='utf-8')
u.log('UMBRA_ASSET_CLEANUP_AUDIT_COMPLETE ' + str(out / 'audit.json'))
