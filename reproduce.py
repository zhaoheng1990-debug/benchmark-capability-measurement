r"""Lookup archive v0.8.1 | Python 3.11 standard library | no network, arguments or model calls.
All output is derived from lookup.csv and folds.csv. Comparison with the reference
tables happens only after generation. No input or reference files are overwritten.
"""
import csv,math,hashlib,tempfile
from pathlib import Path
from fractions import Fraction as F
from collections import Counter,defaultdict
from itertools import product,combinations
from functools import cache
root=Path(__file__).resolve().parent
if not __debug__: raise RuntimeError('Use Python without -O')
def rows(n):
 with (root/'input'/(n+'.csv')).open(encoding='utf-8-sig') as f:return list(csv.DictReader(f))
W=range(128);J=tuple(range(4));I=(1,2);splits=('loo','eight')
fold={int(r['world']):int(r['fold']) for r in rows('folds')}
assert len(rows('folds'))==128 and set(fold)==set(W) and Counter(fold.values())=={j:16 for j in range(8)}
gold={};X={};tokens={};outside=Counter()
for r in rows('lookup'):
 g,w,j,i,a=r['group'],int(r['world']),int(r['position']),int(r['seed']),r['prompt']
 k=g,w,a,i,j
 assert k not in X and gold.setdefault((w,j),int(r['gold']))==int(r['gold'])
 tokens[k]=int(r['first']); hit=tokens[k]==gold[w,j]
 margin=float(r['plain_margin']) if a=='P' else None
 if a=='P':assert math.isfinite(margin) and hit==(margin>1e-6)
 X[k]=(hit,margin);outside[a]+=int(r['outside'])
G=sorted({x[0] for x in X});assert len(G)==4 and set(X)==set(product(G,W,'PIC',I,J))
def pick(v):return 1 if v[0]>v[1] else 2 if v[1]>v[0] else 0
@cache
def score(g,w,a,U):return tuple(int(all(X[g,w,a,i,j][0] for j in U)) for i in I)
E=sorted((g,w) for g,w in product(G,W) if score(g,w,'P',J)==(1,1))
assert len(E)==112 and len(set(w for g,w in E))==82
mins={(g,w):tuple(min(X[g,w,'P',i,j][1] for j in J) for i in I) for g,w in E}
@cache
def target(kind,S,w):
 U=J if kind in ('upper','inclusive') else tuple(j for j in J if j not in S and (kind!='remove_gold' or gold[w,j]!=gold[w,S[0]]))
 assert U and (kind in ('upper','inclusive') or not set(U)&set(S))
 return U
def code(v):return ' '.join(map(str,v))
def train(s,w):return tuple(v for v in W if (w!=v if s=='loo' else fold[v]!=fold[w]))
def counts(g,V,t,kind,S):
 Y=[score(g,v,t,target(kind,S,v)) for v in V]
 return tuple(sum(y[i] for y in Y) for i in (0,1))
o=Path(tempfile.mkdtemp(prefix="run_",dir=root))
def save(n,L):
 with (o/(n+'.csv')).open('w',newline='',encoding='utf-8-sig') as fd:
  b=csv.DictWriter(fd,list(L[0]));b.writeheader();b.writerows(L)
save('training',[dict(split=s,world=w,fold=fold[w],train=code(train(s,w)),excluded=code(sorted(set(W)-set(train(s,w))))) for s,w in product(splits,W)])
save('eligibility',[dict(group=g,world=w,P1=score(g,w,'P',J)[0],P2=score(g,w,'P',J)[1],eligible=int((g,w) in mins)) for g,w in product(G,W)])
# Reconstruct nested fields before using any target.
pairs=[];joint={};K={};S7=[]
for g,w in product(G,W):
 rec={'group':g,'world':w,'fold':fold[w]}
 for a in 'PIC':
  for i in I:
   rec[a+str(i)+'_first']=code(tokens[g,w,a,i,j]for j in J)
   rec[a+str(i)+'_marks']=''.join(str(int(X[g,w,a,i,j][0]))for j in J)
  rec[a+'_match']=int(rec[a+'1_first']==rec[a+'2_first'])
  rec[a+'_pass_match']=int(len(set(score(g,w,a,J)))==1)
 K[g,w]=tuple(rec['P'+str(i)+'_marks'].count('1') for i in I)
 joint[g,w]=tuple(u*v for u,v in zip(score(g,w,'C',J),score(g,w,'I',J)))
 rec.update(K1=K[g,w][0],K2=K[g,w][1],same_total=int(len(set(K[g,w]))==1),same_marks=int(rec['P1_marks']==rec['P2_marks']),perfect=int((g,w)in E),J1=joint[g,w][0],J2=joint[g,w][1],joint_split=int(len(set(joint[g,w]))==2))
 pairs.append(rec)
save('base_512',pairs);perfect=[r for r in pairs if r['perfect']];save('perfect_112',perfect)
for a,t in ['IC','CI']:
 keep=perfect
 for stage in ['ordinary_perfect','same_pass','same_first','extra_perfect']:
  prev=len(keep)
  if stage=='same_pass':keep=[r for r in keep if r[a+'_pass_match']]
  if stage=='same_first':keep=[r for r in keep if r[a+'_match']]
  if stage=='extra_perfect':keep=[r for r in keep if score(r['group'],r['world'],a,J)==(1,1)]
  S7.append(dict(extra=a,target=t,stage=stage,split=sum(1-r[t+'_pass_match']for r in keep),eligible=len(keep),excluded_at_step=prev-len(keep)))
save('S7',S7)
# S4. H pools both seeds, S uses separate histories, K conditions on score.
forecast=[];s4=[];s4c=[]
for g,s in product(G,splits):
 size,step=g.split('_t');step=str(int(step)//1000)+'k'
 calc={}
 for w in W:
  train_w=train(s,w)
  pred={}
  for rule in ['H','HK','S','SK']:
   probs=[]
   for i in (0,1):
    Y=[(K[g,v][j],joint[g,v][j])for v in train_w for j in ((0,1)if rule[0]=='H' else (i,))]
    u=[y for k,y in Y if rule[-1]!='K' or k==K[g,w][i]] or [y for k,y in Y]
    probs.append(F(1+sum(u),2+len(u)))
   c=pick(probs);pred[rule]=c
   y=joint[g,w];lo,hi=(y[c-1],y[c-1]) if c else (min(y),max(y))
   a=pred[rule[0]]
   switch=int(bool(a and c and a!=c))
   rec=dict(group=g,split=s,world=w,rule=rule,p1=probs[0],p2=probs[1],choice=c,y1=y[0],y2=y[1],lo=lo,hi=hi,switch=switch)
   forecast.append(rec);calc[w,rule]=rec
 for scope in ['Perfect','All']:
  for rule in ['H','HK','S','SK']:
   rr=[calc[w,rule]for w in W if scope=='All'or (g,w)in E]
   n=len(rr);l=sum((r['p'+str(i)]-r['y'+str(i)])**2 for r in rr for i in I)/(2*n)
   c=Counter(r['choice']for r in rr);d=n-c[0]
   hit=sum(r['lo']for r in rr if r['choice'])
   co=Counter('tie' if not r['choice'] else 'right' if r['lo'] else 'wrong' for r in rr if r['y1']!=r['y2'])
   def total(k):return sum(r[k] for r in rr)
   s4.append(dict(size=size,step=step,split='8F' if s=='eight'else 'LOO',scope=scope,worlds=n,rule=rule,loss=f'{float(l):.6f}',choose_1=c[1],choose_2=c[2],ties=c[0],passes_decided=hit if d else '',decided=d,passes_min=total('lo'),passes_max=total('hi'),fixed_1=total('y1'),fixed_2=total('y2'),switches=total('switch') if rule.endswith('K')else '',correct_split=co['right'],wrong_split=co['wrong'],ties_split=co['tie']))
 if g=='70M_t143000' and s=='loo':
  for cond in ('unequal','equal','all'):
   sub=[w for w in W if cond=='all' or (K[g,w][0]==K[g,w][1])==(cond=='equal')]
   v=[calc[w,'SK']['lo']-calc[w,'S']['lo'] for w in sub]
   s4c.append(dict(scores=cond,n=len(sub),fixed1=sum(joint[g,w][0]for w in sub),fixed2=sum(joint[g,w][1]for w in sub),history=sum(calc[w,'S']['lo']for w in sub),with_score=sum(calc[w,'SK']['lo']for w in sub),gains=v.count(1),losses=v.count(-1),net=sum(v)))
save('S4',s4);save('S4c',s4c);save('forecast',forecast)
# S5. Paired switch audit. Count strict changes separately from unresolved SK ties.
s5 = []
for group, split, scope in product(G, ('eight', 'loo'), ('All', 'Perfect')):
    records = {(r['world'],r['rule']):r for r in forecast
               if r['group']==group and r['split']==split
               and (scope=='All' or (group,r['world']) in mins)}
    changes = Counter()
    adj_lo = adj_hi = 0
    for w, rule in records:
        if rule != 'SK':
            continue
        before, after = records[w,'S'], records[w,'SK']
        assert before['choice'] != 0
        if not after['choice']:
            changes['ties'] += 1
            adj_lo += after['lo'] - before['lo']
            adj_hi += after['hi'] - before['hi']
        elif before['choice'] != after['choice']:
            changes[before['lo'], after['lo']] += 1
    s5.append(dict(group=group,split='8F' if split=='eight' else 'LOO',
                   scope=scope,worlds=len(records)//4,
                   switches=sum(changes.values())-changes['ties'],
                   gain=changes[0,1],loss=changes[1,0],both=changes[1,1],
                   neither=changes[0,0],ties=changes['ties'],
                   adjustment_lo=adj_lo,adjustment_hi=adj_hi))
save('S5',s5)
logs=['12288 checked, outside retained '+str(outside),'eligible '+str(Counter(g for g,w in E))]
summary=[];influence=[];neg=[];by_pair=[]
for kind,k in [('upper',4),('primary',1),('inclusive',1),('remove_gold',1),('two',2),('three',3)]:
 L=[];rules=['H','A','D']+(['Pmin','Plearn'] if kind=='primary' else [])
 metrics=rules+['A-D','A-H','D-H']+(['Pmin-H','Plearn-H','A-Pmin','A-Plearn','D-Pmin','D-Plearn'] if kind=='primary' else [])
 for s,d in product(splits,['IC','CI']):
  a,t=d;P=[]
  for g,w in E:
   V=train(s,w);assert w not in V and len(V)==(127 if s=='loo' else 112)
   if s=='eight':assert all(fold[v]!=fold[w] for v in V)
   B=[]
   for S in combinations(J,k):
    U=target(kind,S,w);y=score(g,w,t,U);h=counts(g,V,t,kind,S);b=pick(h)
    A=score(g,w,a,S);D=score(g,w,t,S)
    r=dict(kind=kind,split=s,direction=d,group=g,world=w,fold=fold[w],excluded=code(sorted(set(W)-set(V))),S=code(S),target=code(U),ntrain=len(V),hist1=h[0],hist2=h[1],A1=A[0],A2=A[1],D1=D[0],D2=D[1],Y1=y[0],Y2=y[1])
    sel=dict(H=b,A=pick(A) or b,D=pick(D) or b)
    if kind=='primary':
     j=pick(mins[g,w]);Z=[v for v in V if j and (g,v) in mins and pick(mins[g,v])==j]
     z=counts(g,Z,t,kind,S)
     r.update(min1=mins[g,w][0],min2=mins[g,w][1],leader=j,layer=len(Z),layer1=z[0],layer2=z[1])
     sel.update(Pmin=j or b,Plearn=pick(z) or b)
    for key,c in sel.items():r[key+'_choice']=c
    outcomes=[]
    for fallback in ([b] if b else I):
     q={key:y[(c or fallback)-1] for key,c in sel.items()}
     for key in metrics:
      if '-' in key:
       l,u=key.split('-');q[key]=q[l]-q[u]
     outcomes.append(q)
    for key in metrics:
     vals=[q[key] for q in outcomes];r[key+'_lo']=min(vals);r[key+'_hi']=max(vals)
    L.append(r);B.append(r)
    if any(r[key+'_lo']<0 for key in ('A-H','D-H','A-D','D-Pmin','D-Plearn') if key in metrics):neg.append(r.copy())
   assert len(B)==math.comb(4,k)
   u=dict(kind=kind,split=s,direction=d,group=g,world=w)
   for key in metrics:
    for suffix in ['lo','hi']:
     col=key+'_'+suffix;u[col]=F(sum(x[col] for x in B),len(B))
    u[key+'_gain']=F(sum(x[key+'_lo']>0 for x in B),len(B));u[key+'_loss']=F(sum(x[key+'_hi']<0 for x in B),len(B))
   P.append(u);by_pair.append(u)
  def stats(scope,R,keys):
   for key in keys:
    lo,hi,gain,loss=[sum(u[key+'_'+field] for u in R) for field in ('lo','hi','gain','loss')]
    summary.append(dict(kind=kind,split=s,direction=d,scope=scope,metric=key,n=len(R),worlds=len({u['world'] for u in R}),total_lo=lo,total_hi=hi,rate_lo=float(lo/len(R)),rate_hi=float(hi/len(R)),positive= gain,negative=loss,pairs_up=sum(u[key+'_lo']>0 for u in R),pairs_down=sum(u[key+'_hi']<0 for u in R)))
  stats('all',P,metrics)
  for g in G:
   stats(g,[u for u in P if u['group']==g],metrics)
   if kind=='primary':stats('omit_'+g,[u for u in P if u['group']!=g],metrics)
  if kind=='primary':
   worlds=sorted({w for g,w in E})
   for key in ['A-D','A-H','D-H']:
    total=[sum(u[key+'_'+b] for u in P) for b in ['lo','hi']]
    eq=[F(),F()]
    for w in worlds:
     R=[u for u in P if u['world']==w];m=len(R)
     row=dict(split=s,direction=d,metric=key,world=w,m=m)
     for j,b in enumerate(['lo','hi']):
      val=sum(u[key+'_'+b] for u in R);eq[j]+=val/m
      after=(total[j]-val)/(len(P)-m)
      row.update({b+'_world':val/m,b+'_omit':after,b+'_change':after-total[j]/len(P)})
     influence.append(row)
    logs.append(f'{s} {d} {key} equal-world '+str([str(v/len(worlds)) for v in eq]))
  logs.append(f'{kind} {s} {d} '+str({key:str(sum(u[key+"_lo"] for u in P)) for key in metrics}))
 save(kind,L);logs.append(f'{kind} rows {len(L)} H ties {sum(not x["H_choice"] for x in L)}')
def union(n,R):
 keys=dict.fromkeys(k for r in R for k in r)
 save(n,[dict(keys,**r) for r in R])
union('negative_examples',neg);union('pairs',by_pair);save('summary',summary);save('world_influence',influence)
(o/'run.log').write_text('\n'.join(logs)+'\n','utf8')
print('\n'.join(logs))
# Reader tables. Fractional success counts average positions within pairs.
summary_index={(r['kind'],r['direction'],r['metric']):r['total_lo'] for r in summary if r['split']=='loo' and r['scope']=='all'}
s9=[]
for k,d in product(['primary','remove_gold','upper'],['IC','CI']):
 h,a,dr,delta=[summary_index[k,d,m]for m in ['H','A','D','A-D']]
 s9.append(dict(kind=k,target=d[1],history=float(h),auxiliary=float(a),direct=float(dr),gap_pp='' if k=='upper'else f'{float(100*delta/len(E)):.2f}'))
save('S9',s9)
def md(name,data,cols):
 return '\n'.join(['## '+name,'','| '+' | '.join(cols)+' |','|'+'---|'*len(cols)]+['| '+' | '.join(str(v)for v in row)+' |' for row in data]+['',''])
page='# Lookup results\n\n'
for s in ['LOO','8F']:
 data=[]
 for r,v in zip(s4[2::4],s4[3::4]):
  if r['split']!=s:continue
  def interval(a):
   l,h=a['passes_min'],a['passes_max']
   return l if l==h else f'{l}–{h}'
  data.append([r['size'],r['step'],r['scope'],r['worlds'],r['loss'],v['loss'],interval(r),interval(v),r['ties'],v['ties']])
 page+=md('S4 '+s,data,'Size Step Scope N Loss_S Loss_SK Pass_S Pass_SK Ties_S Ties_SK'.split())
page+=md('S4c',[r.values() for r in s4c],s4c[0])
page+=md('S7',[[b[0]['extra'],b[0]['target']]+[str(x['split'])+' / '+str(x['eligible']) for x in b]for b in [S7[:4],S7[4:]]],['Extra','Target','Perfect P','Same pass','Same first choices','Both extra perfect'])
page+=md('S9',[r.values()for r in s9],s9[0])
(o/'tables.md').write_bytes(page.encode('utf-8'))
scope=[]
for g in G:
 a=[r for r in pairs if r['group']==g and r['P_match']]
 for k in [1,2,4,8,16,32,64,128]:
  m=len(a);n=sum(r['joint_split'] for r in a);prob=math.comb(m-1,k-1)/math.comb(127,k-1)
  scope.append(dict(group=g,worlds=k,queries=k*4,anchors=m,eligible_split=n,survival=prob,expected_split_anchors=n*prob))
save('scope',scope)
# Validate only after every table and row has been computed.
for line in (root/'expected.sha256').read_text().splitlines():
 h,name=line.split()
 path=(root if name.startswith('input/') else o)/name
 if hashlib.sha256(path.read_bytes()).hexdigest()!=h:raise ValueError('Unexpected digest: '+name)
print('PASS. Results in',o)
