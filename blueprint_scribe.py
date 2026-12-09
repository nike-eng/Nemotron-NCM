import ast, hashlib, json, re, subprocess
from datetime import datetime, timezone
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent
OUTPUT_FILE = ROOT_DIR / 'PROJECT_BLUEPRINT.md'
IGNORE_DIRS = {'.git', '__pycache__', '.ipynb_checkpoints', 'target', 'node_modules', '.godot', 'unsloth_compiled_cache'}
BT = chr(96)
NL = chr(10)

def _run_git(args):
    try:
        return subprocess.run(['git', '-C', str(ROOT_DIR), *args], capture_output=True, text=True, check=True).stdout.strip()
    except Exception:
        return 'N/A'

def _sha256(path):
    h = hashlib.sha256()
    with open(path, 'rb') as f:
        for chunk in iter(lambda: f.read(65536), b''):
            h.update(chunk)
    return h.hexdigest()[:12]

def _py_symbols(source):
    info = {'imports': [], 'classes': [], 'functions': [], 'constants': []}
    try:
        tree = ast.parse(source)
    except SyntaxError as e:
        info['functions'].append(f'SyntaxError: {e}')
        return info
    for node in tree.body:
        if isinstance(node, ast.Import):
            info['imports'].extend(a.name for a in node.names)
        elif isinstance(node, ast.ImportFrom) and node.module:
            info['imports'].append(node.module)
        elif isinstance(node, ast.Assign):
            for t in node.targets:
                if isinstance(t, ast.Name) and t.id.isupper():
                    info['constants'].append(t.id)
        elif isinstance(node, ast.ClassDef):
            methods = []
            for item in node.body:
                if isinstance(item, ast.FunctionDef):
                    args = [a.arg for a in item.args.args]
                    ret = f' -> {ast.unparse(item.returns)}' if item.returns else ''
                    methods.append(f'{item.name}({", ".join(args)}){ret}')
            raw_d = (ast.get_docstring(node) or '').splitlines()
            info['classes'].append({'name': node.name, 'doc': raw_d if raw_d else '', 'methods': methods})
        elif isinstance(node, ast.FunctionDef):
            args = [a.arg for a in node.args.args]
            ret = f' -> {ast.unparse(node.returns)}' if hasattr(node, 'returns') and node.returns else ''
            raw_d = (ast.get_docstring(node) or '').splitlines()
            info['functions'].append({'sig': f'{node.name}({", ".join(args)}){ret}', 'doc': raw_d if raw_d else ''})
    return info

def _polyglot_symbols(source, ext):
    pats = {
        '.rs': r'^\s*(?:pub\s+)?(?:struct|enum|fn|trait|impl|const|static)\s+[A-Za-z0-9_<>:]+.*',
        '.cpp': r'^\s*(?:struct|class|void|int|float|double|bool|auto|template)\s+[A-Za-z0-9_:*&<>]+\s*\(.*?\)',
        '.h': r'^\s*(?:struct|class|void|int|float|double|bool|auto)\s+[A-Za-z0-9_:*&<>]+\s*\(.*?\)',
        '.wgsl': r'^\s*(?:struct|fn|@compute|@vertex|@fragment|var<[^>]+>)\s+.*',
        '.lua': r'^\s*(?:local\s+)?function\s+[A-Za-z0-9_.:]+\s*\(.*?\)',
        '.gd': r'^\s*(?:extends|class_name|func|signal|var|const)\s+[A-Za-z0-9_]+.*',
    }
    pat = pats.get(ext)
    return [l.strip()[:110] for l in source.splitlines() if re.match(pat, l)] if pat else []

def _dir_tree(base, prefix=''):
    entries = sorted([p for p in base.iterdir() if p.name not in IGNORE_DIRS], key=lambda p: (p.is_file(), p.name.lower()))
    lines = []
    for idx, entry in enumerate(entries):
        conn = '└── ' if idx == len(entries) - 1 else '├── '
        if entry.is_dir():
            lines.append(f'{prefix}{conn}**{entry.name}/**')
            lines.extend(_dir_tree(entry, prefix + ('    ' if idx == len(entries) - 1 else '│   ')))
        else:
            lines.append(f'{prefix}{conn}{BT}{entry.name}{BT} ({entry.stat().st_size / 1024:.1f} KB)')
    return lines

def _lora_and_ds():
    out = []
    cfg_p = ROOT_DIR / 'titan_engine_lora' / 'adapter_config.json'
    if cfg_p.exists():
        c = json.loads(cfg_p.read_text(encoding='utf-8', errors='ignore'))
        out.append(f'- **LoRA Adapter:** {BT}titan_engine_lora/{BT} | Base: {BT}{c.get("base_model_name_or_path")}{BT} | r={c.get("r")}, alpha={c.get("lora_alpha")}')
    ds_p = ROOT_DIR / 'cyberdeck_verified_dataset.jsonl'
    if ds_p.exists():
        recs = [l for l in ds_p.read_text(encoding='utf-8', errors='ignore').splitlines() if l.strip()]
        out.append(f'- **Verified Dataset:** {BT}cyberdeck_verified_dataset.jsonl{BT} (**{len(recs)}** verified builds, {ds_p.stat().st_size / 1024:.1f} KB)')
    return NL.join(out) if out else '- No LoRA or dataset artifacts detected.'

def generate_project_blueprint():
    now = datetime.now(timezone.utc).strftime('%Y-%m-%d %H:%M:%S UTC')
    head = _run_git(['rev-parse', '--short', 'HEAD'])
    branch = _run_git(['rev-parse', '--abbrev-ref', 'HEAD'])
    commits = _run_git(['log', '-n', '12', '--pretty=format:- %h (%ad) — %s', '--date=short'])
    fence = BT * 3
    files = sorted([p for p in ROOT_DIR.rglob('*') if p.is_file() and not any(x in IGNORE_DIRS for x in p.parts)], key=lambda p: str(p.relative_to(ROOT_DIR)).lower())
    tot_loc, tot_bytes, exts, details, edges = 0, 0, {}, [], []
    text_exts = {'.py', '.rs', '.cpp', '.h', '.wgsl', '.lua', '.gd', '.toml', '.json', '.jsonl', '.md', '.tscn', '.tres'}
    for fp in files:
        if fp.name == OUTPUT_FILE.name:
            continue
        rel = str(fp.relative_to(ROOT_DIR))
        ext = fp.suffix.lower()
        sz = fp.stat().st_size
        tot_bytes += sz
        exts[ext or 'none'] = exts.get(ext or 'none', 0) + 1
        sha = _sha256(fp)
        if ext in text_exts and sz < 2_000_000:
            raw = fp.read_text(encoding='utf-8', errors='ignore')
            loc = len(raw.splitlines())
            tot_loc += loc
            blk = [f'### {BT}{rel}{BT}', f'- **Size:** {sz:,} bytes | **Lines:** {loc} | **SHA-256:** {sha}']
            if ext == '.py':
                s = _py_symbols(raw)
                if s['imports']:
                    u = sorted(set(s['imports']))
                    blk.append(f'- **Imports:** {", ".join(u)}')
                    for imp in u:
                        if (ROOT_DIR / f'{imp}.py').exists():
                            edges.append(f'    {fp.stem} --> {imp}')
                if s['constants']:
                    blk.append(f'- **Constants:** {", ".join(s["constants"])}')
                for cls in s['classes']:
                    blk.append(f'- **Class {BT}{cls["name"]}{BT}**' + (f': {cls["doc"]}' if cls['doc'] else ''))
                    for m in cls['methods']:
                        blk.append(f'  - {BT}def {m}{BT}')
                for fn in s['functions']:
                    if isinstance(fn, dict):
                        blk.append(f'- **Function {BT}def {fn["sig"]}{BT}**' + (f': {fn["doc"]}' if fn['doc'] else ''))
                    else:
                        blk.append(f'- {fn}')
            elif ext in {'.rs', '.cpp', '.h', '.wgsl', '.lua', '.gd'}:
                decls = _polyglot_symbols(raw, ext)
                if decls:
                    blk.append('- **Symbols & Entrypoints:**')
                    for d in decls[:35]:
                        blk.append(f'  - {BT}{d}{BT}')
            details.append(NL.join(blk))
        else:
            details.append(f'### {BT}{rel}{BT}' + NL + f'- **Binary/Large Asset:** {sz:,} bytes | **SHA-256:** {sha}')
    ext_str = ', '.join(f'{k}: {exts.get(k)}' for k in sorted(exts, key=exts.get, reverse=True))
    mermaid = NL.join(sorted(set(edges))) if edges else '    cyberdeck_os --> cloud_brain'
    manifest = NL.join([
        f'# TITANRAGE / AI CYBERDECK OS — MASTER TECHNICAL BLUEPRINT',
        f'> **Auto-Generated Exhaustive System Manifest** | **Updated:** {now} | **Branch:** {branch} ({head})',
        '', '## 1. Interactive AST Dependency Graph', '', f'{fence}mermaid', 'graph TD', mermaid, f'{fence}',
        '', '## 2. Live Repository Telemetry',
        f'- **Working Dir:** {ROOT_DIR} | **HF Cache:** /tmp/hf_cache',
        f'- **Tracked Files:** {len(files)} ({ext_str}) | **Total LOC:** {tot_loc:,} ({tot_bytes/1024:.1f} KB)',
        '', '## 3. LoRA Adapter & Verified Dataset Status', _lora_and_ds(),
        '', '## 4. Complete File Tree', f'{fence}text', NL.join(_dir_tree(ROOT_DIR)), f'{fence}',
        '', '## 5. Recent Git Commits', commits,
        '', '## 6. Exhaustive Module & Symbol-Level Inventory', '', (NL*2).join(details),
    ])
    OUTPUT_FILE.write_text(manifest, encoding='utf-8')
    print(f'[BlueprintScribe] Generated {OUTPUT_FILE} ({len(manifest):,} chars, {tot_loc:,} LOC indexed)')
    return OUTPUT_FILE
if __name__ == "__main__":
    generate_project_blueprint()
