import hashlib,json
from pathlib import Path

root=Path(__file__).resolve().parents[1]
source=json.loads((root/'provenance/source_manifest.json').read_text(encoding='utf-8'))
figures=json.loads((root/'provenance/figure_manifest.json').read_text(encoding='utf-8'))
for row in source+figures:
    path=root/row['path']
    if not path.is_file() or hashlib.sha256(path.read_bytes()).hexdigest()!=row['sha256']:
        raise SystemExit(f'Missing or changed file: {row["path"]}')
print(f'Verified {len(source)} original files and {len(figures)} extracted figures.')
