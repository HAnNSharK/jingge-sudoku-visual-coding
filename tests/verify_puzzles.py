"""Independent bitmask backtracking verifier and reproducibility checks."""
from pathlib import Path
import json,importlib.util,xml.etree.ElementTree as ET,hashlib
root=Path(__file__).resolve().parents[1]
data=json.loads((root/'input/puzzles.json').read_text(encoding='utf8'))
mask=0x3FE
def exhaustive(grid):
    a=list(grid); r=[0]*9;c=[0]*9;b=[0]*9; count=0; answer=None
    def pos(i):return i//9,i%9,(i//27)*3+(i%9)//3
    for i,n in enumerate(a):
        if n==0: continue
        x,y,z=pos(i);bit=1<<n
        if not (1<=n<=9) or ((r[x]|c[y]|b[z])&bit):return 0,None
        r[x]|=bit;c[y]|=bit;b[z]|=bit
    def search():
        nonlocal count,answer
        if count>1:return
        ii=-1; best=10; m=0
        for i,v in enumerate(a):
            if v:continue
            x,y,z=pos(i);bits=mask&~(r[x]|c[y]|b[z]); n=bits.bit_count()
            if n==0:return
            if n<best:ii,best,m=i,n,bits
        if ii==-1:count+=1;answer=list(a);return
        x,y,z=pos(ii)
        while m and count<2:
            bit=m&(-m);m^=bit;v=bit.bit_length()-1
            a[ii]=v;r[x]|=bit;c[y]|=bit;b[z]|=bit
            search()
            a[ii]=0;r[x]^=bit;c[y]^=bit;b[z]^=bit
    search();return count,answer
report=[]
for p in data['puzzles']:
    g=p['grid'];s=p['solution'];n,ans=exhaustive(g)
    assert n==1 and ans==s and len(g)==81 and sum(x!=0 for x in g)==p['clues']
    assert all(not v or v==s[i] for i,v in enumerate(g))
    report.append({'check':p['id'],'status':'PASS','clues':p['clues'],'solution_count':n,'seed':p['seed']})
    print(f"PASS {p['id']} {p['clues']} clues {n} unique solution")
spec=importlib.util.spec_from_file_location('generate',root/'input/generate_puzzles.py')
module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module)
assert module.generate()==data
report.append({'check':'deterministic regeneration','status':'PASS'})
svg=ET.parse(root/'input/layout-reference.svg').getroot()
assert svg.get('width')=='1440' and svg.get('height')=='900'
report.append({'check':'source SVG XML valid 1440x900','status':'PASS'})
print('PASS deterministic regeneration')
print('PASS reference SVG valid')
(root/'evidence/puzzle-results.json').write_text(json.dumps(report,indent=2)+'\n')
