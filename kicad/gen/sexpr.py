"""Minimal s-expression reader/writer for KiCad files."""
import re

class Sym(str):
    pass

_tok = re.compile(r'\s*(\(|\)|"(?:[^"\\]|\\.)*"|[^\s()"]+)')

def parse(text):
    pos = 0
    stack = [[]]
    n = len(text)
    while True:
        m = _tok.match(text, pos)
        if not m:
            break
        t = m.group(1)
        pos = m.end()
        if t == '(':
            new = []
            stack[-1].append(new)
            stack.append(new)
        elif t == ')':
            stack.pop()
        elif t[0] == '"':
            stack[-1].append(t[1:-1].replace('\\"', '"').replace('\\\\', '\\'))
        else:
            stack[-1].append(Sym(t))
    return stack[0][0]

def dump(x, ind=0):
    if isinstance(x, list):
        simple = all(not isinstance(i, list) for i in x)
        if simple:
            return '(' + ' '.join(dump(i) for i in x) + ')'
        pad = '\t' * (ind + 1)
        out = '(' + dump(x[0])
        for i in x[1:]:
            if isinstance(i, list):
                out += '\n' + pad + dump(i, ind + 1)
            else:
                out += ' ' + dump(i)
        return out + '\n' + '\t' * ind + ')'
    if isinstance(x, Sym):
        return str(x)
    if isinstance(x, str):
        return '"' + x.replace('\\', '\\\\').replace('"', '\\"').replace('\n', '\\n') + '"'
    if isinstance(x, float):
        return ('%.4f' % x).rstrip('0').rstrip('.')
    return str(x)

def find(x, name):
    return [i for i in x if isinstance(i, list) and i and i[0] == name]
