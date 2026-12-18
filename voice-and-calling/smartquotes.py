#!/usr/bin/env python3
"""Curly quotes and apostrophes in text only (never inside tags, script or style)."""
import re, sys
src = open(sys.argv[1], encoding="utf-8").read()
parts = re.split(r'(<script\b.*?</script>|<style\b.*?</style>|<!--.*?-->|<(?:[^>"\']|"[^"]*"|\'[^\']*\')+>)', src, flags=re.S)
OPENERS = set(' \n\t([{—–/“‘')
prev = ' '
out = []
for p in parts:
    if not p:
        continue
    if p.startswith('<'):
        # block-level tags reset context
        if re.match(r'</?(p|li|div|h\d|span class="(orig|gloss|lab)|cite|b|footer|summary|section|header|td|th)\b', p):
            pass
        out.append(p)
        if re.match(r'<(p|li|h\d|div|section|header|footer|summary|cite|ol|ul)\b', p):
            prev = ' '
        continue
    s = []
    for ch in p:
        if ch == '"':
            ch = '“' if prev in OPENERS else '”'
        elif ch == "'":
            ch = '‘' if prev in OPENERS else '’'
        s.append(ch)
        prev = ch
    out.append(''.join(s))
open(sys.argv[1], 'w', encoding='utf-8').write(''.join(out))
