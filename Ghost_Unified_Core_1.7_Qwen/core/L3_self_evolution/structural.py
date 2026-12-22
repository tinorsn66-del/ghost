"""Read-only observations; no decisions, writes or execution of target code."""
from .architecture import Architecture

def inspect(root):
    report = Architecture(root).scan()
    links = []
    for f in report['files']:
        a = 'file:' + f['file']
        for s in f['symbols']:
            links.append({'a': a, 'b': 'symbol:'+f['file']+':'+s['name'], 'relation': 'defines', 'line': s['line']})
        for i in f['imports']:
            links.append({'a': a, 'b': 'module:'+i['module'], 'relation': 'imports_syntax', 'line': i['line']})
    return {'architecture': report, 'links': links}
