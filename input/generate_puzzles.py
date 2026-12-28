"""Original puzzle generator. Python standard library only. Fixed seed; uniqueness by exhaustive solution counting."""
import json,random,pathlib
N=9
def solve_count(grid, limit=2):
    g=list(grid); count=0; answer=None
    rows=[set() for _ in range(9)]; cols=[set() for _ in range(9)]; boxes=[set() for _ in range(9)]
    def loc(i): return i//9,i%9,(i//27)*3+(i%9)//3
    for i,n in enumerate(g):
        if n:
            r,c,b=loc(i)
            if n in rows[r] or n in cols[c] or n in boxes[b]: return 0,None
            rows[r].add(n); cols[c].add(n); boxes[b].add(n)
    def dfs():
        nonlocal count,answer
        if count>=limit:return
        idx=-1; options=None
        for i,n in enumerate(g):
            if not n:
                r,c,b=loc(i); cand=set(range(1,10))-rows[r]-cols[c]-boxes[b]
                if not cand:return
                if options is None or len(cand)<len(options):idx,options=i,cand
                if len(cand)==1:break
        if idx==-1:
            count+=1; answer=list(g);return
        r,c,b=loc(idx)
        for v in sorted(options):
            g[idx]=v;rows[r].add(v);cols[c].add(v);boxes[b].add(v)
            dfs()
            rows[r].remove(v);cols[c].remove(v);boxes[b].remove(v);g[idx]=0
            if count>=limit:break
    dfs()
    return count,answer
def create(seed,target):
    rng=random.Random(seed)
    groups=lambda: rng.sample(list(range(3)),3)
    rows=[g*3+r for g in groups() for r in groups()]
    cols=[g*3+c for g in groups() for c in groups()]
    nums=rng.sample(list(range(1,10)),9)
    solved=[nums[(r*3+r//3+c)%9] for r in rows for c in cols]
    g=solved.copy(); order=list(range(81));rng.shuffle(order)
    for i in order:
        if sum(n!=0 for n in g)==target:break
        old=g[i];g[i]=0
        if solve_count(g)[0]!=1:g[i]=old
    if sum(n!=0 for n in g)!=target:return create(seed+10000,target)
    assert solve_count(g)==(1,solved)
    return g, solved,seed
def generate():
    puzzles=[]
    for key,name,target,seed in [('easy','Easy',42,1068301),('medium','Medium',34,1068302),('hard','Hard',27,1068303)]:
        grid,solved,actual=create(seed,target)
        puzzles.append({'id':key,'name':name,'clues':target,'seed':actual,'grid':grid,'solution':solved})
    return {'version':1,'puzzles':puzzles}
if __name__=='__main__':
    path=pathlib.Path(__file__).with_name('puzzles.json')
    path.write_text(json.dumps(generate(),ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    print([(p['id'],p['clues']) for p in generate()['puzzles']])
