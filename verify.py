"""Verify the shipped files, records and source hashes before regenerating evidence."""
from pathlib import Path
import hashlib, json, re
if not __debug__:raise SystemExit('Enable assertions.')
d=Path(__file__).resolve().parent
def read(n):return (d/n).read_text('utf-8')
def sha(n):return hashlib.sha256((d/n).read_bytes()).hexdigest()
files={}
for line in read('SHA256SUMS').splitlines():
    h,n=line.split('  ',1)
    assert (d/n).resolve().is_relative_to(d) and n not in files
    assert h==sha(n),n
    files[n]=h
m=json.loads(read('paper.json'))
assert files[m['pdf']['path']]==m['pdf']['sha256']
assert files[m['tex']['path']]==m['tex']['sha256']
assert len([n for n in files if n.endswith('.pdf')])==1
log=read('evidence/lean.txt')
kernel=read('evidence/kernel.txt')
assert log.startswith('Lean (version 4.34.1') and 'Mathlib d13f23b723b8a846827a245b89c10fc7d3f11612' in log
assert kernel.startswith('\n'.join(log.splitlines()[:2])+'\nleanchecker --verbose ')
assert kernel.endswith('exit code 0\n')
reports=m['declarations']
assert sorted(re.findall(r'^replaying \w+\.(\w+)$',kernel,re.M))==sorted(reports)
assert sorted(p.stem for p in (d/'lean').glob('*.lean'))==sorted(reports)
for module,n in reports.items():
    f='lean/'+module+'.lean'
    assert files[f]+'  '+module+'.lean' in log
    assert len(re.findall(r'^#print axioms ',read(f),re.M))==n
    assert m['repository']+'/blob/'+m['version']+'/'+f in read(m['tex']['path'])
rows=[s for s in log.splitlines() if 'depends on axioms:' in s or 'does not depend on any axioms' in s]
assert len(rows)==sum(reports.values())
for s in rows:
    if 'depends on axioms:' in s:
        assert set(s.split('[')[1].split(']')[0].split(', ')) <= {'propext','Classical.choice','Quot.sound'}
for n in files:
    if n.startswith('evidence/') and n.endswith('.json'):
        assert json.loads(read(n))
print('Verified',len(files),'hashes and',len(rows),'recorded axiom reports in',len(reports),'modules.')
