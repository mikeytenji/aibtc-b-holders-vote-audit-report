import json, collections
v=json.load(open('repo/snapshot/voters.json'))
h=json.load(open('repo/snapshot/holders.json'))
e=json.load(open('repo/snapshot/excluded.json'))
tot=sum(int(x['amount']) for x in v)
print('voters',len(v),'sum',tot,'TOTAL_POINTS match',tot==50485378492293923)
print('dupes',[a for a,c in collections.Counter(x['who'] for x in v).items() if c>1])
print('min B',min(int(x['amount']) for x in v)/1e8)
elig=h['eligible']; print('eligible',len(elig),'sum',sum(int(x['amount']) for x in elig))
print('excluded sum',sum(int(x['amount']) for x in e),'supply check',sum(int(x['amount']) for x in elig)+sum(int(x['amount']) for x in e))
vset={x['who'] for x in v}; eset={x['who'] for x in e}
print('overlap voters/excluded',vset&eset)
ge100=[x for x in elig if int(x['amount'])>=100*10**8]
print('eligible >=100B',len(ge100),'missing from voters',[x['who'] for x in ge100 if x['who'] not in vset])
print('voters not in eligible>=100',[x['who'] for x in v if x['who'] not in {y['who'] for y in ge100}])
# contract rows match voters.json?
import re
src=open('repo/contracts/b-blocks-vote.clar').read()
rows=re.findall(r"\{ who: '([A-Z0-9.]+), points: u(\d+) \}",src)
print('contract rows',len(rows),'sum',sum(int(p) for _,p in rows))
cmap=dict(rows); print('contract vs voters mismatch',[x['who'] for x in v if cmap.get(x['who'])!=x['amount']])
print('contract bytes',len(src.encode()))
# TERMS
terms=re.search(r'\(define-constant TERMS "(.*)"\)',src).group(1)
print('TERMS chars',len(terms))
print('arith',6927171-304000-884673, 2291.9*386)
# concentration / quorum scenarios
srt=sorted(v,key=lambda x:-int(x['amount']))
cum=0
for i,x in enumerate(srt[:6],1):
    cum+=int(x['amount']); print(f'top{i} cum {cum/tot*100:.4f}%')
print('QUORUM',tot//10, tot//10/1e8,'B')
print('top1+top2 vs quorum', (int(srt[0]['amount'])+int(srt[1]['amount']))>=tot//10)
