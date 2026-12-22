"""Write the real sizes of the files loaded at the start into phone/site/main.js, for the progress bar."""
import os, re
S = os.path.dirname(os.path.abspath(__file__)) + '/../phone/site/'
b = open(S + 'main.js').read()
m = re.search(r"const SIZE = \{(.*?)\};", b)
names = re.findall(r"'([^']+)':", m[1])
open(S + 'main.js', 'w').write(b[:m.start(1)] + ' ' + ', '.join(f"'{n}': {os.path.getsize(S + n)}" for n in names) + ' ' + b[m.end(1):])
