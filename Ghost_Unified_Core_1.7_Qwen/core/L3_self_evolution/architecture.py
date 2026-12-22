import ast
import hashlib
from pathlib import Path

class Architecture:
    def __init__(self, root):
        self.root = Path(root).resolve()
        if not self.root.is_dir():
            raise ValueError('Source root must be a directory')

    def scan(self):
        files, issues = [], []
        for path in sorted(self.root.rglob('*.py')):
            rel = path.relative_to(self.root)
            if any(p.startswith('.') or p in ('__pycache__', 'venv', 'backups', 'runs', 'reference', 'legacy') for p in rel.parts):
                continue
            if path.is_symlink() or not path.resolve().is_relative_to(self.root):
                continue
            if not path.is_file() or path.stat().st_size > 2_000_000:
                issues.append({'file': str(rel), 'kind': 'skipped_size_or_type'})
                continue
            try:
                raw = path.read_bytes()
                tree = ast.parse(raw, filename=str(rel))
            except (OSError, SyntaxError, ValueError) as exc:
                issues.append({'file': str(rel), 'kind': 'parse_error', 'detail': str(exc)})
                continue
            visitor = Inventory()
            visitor.visit(tree)
            files.append({'file': str(rel), 'sha256': hashlib.sha256(raw).hexdigest(),
                          'symbols': visitor.symbols, 'imports': visitor.imports, 'calls': visitor.calls})
        return {'files': files, 'issues': issues, 'method': 'static_ast', 'call_resolution': 'syntactic_only'}

class Inventory(ast.NodeVisitor):
    def __init__(self):
        self.scope = []
        self.symbols, self.imports, self.calls = [], [], []

    def definition(self, node, kind):
        self.scope.append(node.name)
        self.symbols.append({'name': '.'.join(self.scope), 'kind': kind, 'line': node.lineno,
                             'end_line': node.end_lineno})
        self.generic_visit(node)
        self.scope.pop()

    def visit_ClassDef(self, node): self.definition(node, 'class')
    def visit_FunctionDef(self, node): self.definition(node, 'function')
    def visit_AsyncFunctionDef(self, node): self.definition(node, 'async_function')
    def visit_Import(self, node):
        for alias in node.names:
            self.imports.append({'module': alias.name, 'alias': alias.asname, 'line': node.lineno})
    def visit_ImportFrom(self, node):
        self.imports.append({'module': '.' * node.level + (node.module or ''), 'names': [a.name for a in node.names], 'line': node.lineno})
    def visit_Call(self, node):
        self.calls.append({'caller': '.'.join(self.scope) or '<module>', 'target': ast.unparse(node.func), 'line': node.lineno})
        self.generic_visit(node)

def compare(old, new):
    a = {f['file']: f['sha256'] for f in old['files']}
    b = {f['file']: f['sha256'] for f in new['files']}
    return {'added': sorted(b.keys()-a.keys()), 'removed': sorted(a.keys()-b.keys()),
            'changed': sorted(k for k in a.keys() & b.keys() if a[k]!=b[k])}

def inspect_core(core, root):
    report = Architecture(root).scan()
    row = core.db.execute("SELECT payload FROM l2_experience WHERE source='l3.static_ast' ORDER BY id DESC LIMIT 1").fetchone()
    import json
    changes = compare(json.loads(row[0])['architecture'], report) if row else None
    payload = {'architecture': report, 'changes': changes}
    return core.memory.record('observation', payload, 'l3.static_ast', 1.0), payload
