"""Independent coordinate-based differential audit of the compact compiler."""
import itertools,random,argparse
import jeoheui_11x11_compact as m
parser=argparse.ArgumentParser(description=__doc__)
parser.add_argument("--construction", type=lambda x: int(x) if x.isdigit() else x, choices=(9,10,11,"9x11","9x10"), default=11)
construction=parser.parse_args().construction
th,tw,bh,bw={9:(9,9,4,4),"9x10":(9,10,4,4),"9x11":(9,11,4,4),10:(10,10,4,5),11:(11,11,4,4)}[construction]
MOV={0:(0,1),2:(0,2),4:(0,-1),6:(0,-2),8:(-1,0),12:(-2,0),13:(1,0),17:(2,0)}
REV={2,3,4,5,6,8,10,12,14,16,17}
class Graph:
 def __init__(self,rows,hrect,vrect,mod):
  self.rows=rows;self.H=len(rows);self.W=max(map(len,rows));self.hrect=hrect;self.vrect=vrect;self.mod=mod;self.ext=[(min(r for r,s in enumerate(rows) if c<len(s)),max(r for r,s in enumerate(rows) if c<len(s))) for c in range(self.W)];self.cache={};self.badwrap=set()
 def node(self,s):
  r,c,dr,dc=s;rows=self.rows;n=ord(rows[r][c])-44032 if c<len(rows[r]) else -1;l=None;o=-1
  if 0<=n<11172:
   o,v,f=n//588,n//28%21,n%28;l=(o,f) if o!=11 else None
   if o==18:return l,{}
   if v in MOV:dr,dc=MOV[v]
   elif v==18:dr=-dr
   elif v==19:dr,dc=-dr,-dc
   elif v==20:dc=-dc
  def step(k):
   a,b=dr*k,dc*k;nr,nc=r+a,c+b
   lo,hi=((0,self.H-1) if self.vrect else self.ext[c]) if a else (0,(self.W if self.hrect else len(rows[r]) or self.W)-1)
   x=nr if a else nc
   if not lo<=x<=hi:
    if abs(a)+abs(b)!=1:self.badwrap.add(s)
    x=lo+(x-lo)%(hi-lo+1) if self.mod else (hi if x<lo else lo)
   return (x,c,a,b) if a else (r,x,a,b)
  return l,{k:step(k) for k in (1,-1) if k==1 or o in REV}
 def resolve(self,s):
  seen=set();path=[]
  while s not in seen and s not in self.cache:
   seen.add(s);path.append(s);l,e=self.node(s)
   if l is not None:
    self.cache[s]=(s,l,e);break
   s=e[1]
  a=self.cache.get(s,(None,None,{}))
  for x in path:self.cache[x]=a
  return a

def compare(a,b):
 q=[((0,0,1,0),(0,0,1,0),())];seen=set()
 while q:
  s,t,path=q.pop();s,l,x=a.resolve(s);t,k,y=b.resolve(t)
  if (s,t) in seen:continue
  seen.add((s,t))
  if l!=k or x.keys()!=y.keys():return (path,s,t,l,k)
  q.extend((x[i],y[i],path+(i,)) for i in x)
 return None

def pat(h,v):
 kinds={(True,True):'nop',(False,True):'nop_ignored_h',(True,False):'nop_ignored_v',(False,False):'nop_ignored'}
 return tuple(tuple(kinds[h or c==1,v or r==1] for c in range(3)) for r in range(3))
programs=['하','야','차','x','뱌하','뷰\n하','뷰\n\n하','\n뷰하','뱌x\n차\n하야','아차야\n하','뷰\n박\nx','뱌x차\n차\nx야하아\n우x']
for a,b in itertools.product('아야우유희차박x',repeat=2): programs.extend([a+b,a+'\n'+b])
for i,v in itertools.product((11,14,18),range(21)):programs.append(chr(44032+588*i+28*v))
for a,b,c in itertools.product('뱌뷰박차하아야x',repeat=3):programs.extend([a+b+c,a+'\n'+b+'\n'+c,a+b+'\n'+c,a+'\n'+b+c])
rng=random.Random(20261212)
for i in range(100):
 h,w=rng.randint(1,5),rng.randint(1,5);ls=[w if i%2==0 else rng.randint(0,w) for _ in range(h)];ls[-1]=max(1,ls[-1]);programs.append('\n'.join(''.join(rng.choice(('x',' ',chr(44032+588*rng.choice([11,11,14,7,6,rng.randrange(19)])+28*rng.randrange(21)+rng.randrange(28)))) for j in range(k)) for k in ls))
# Only one target mode needed if every reached wrap is unit speed and grid rectangle.
programs=list(dict.fromkeys(programs));print('programs',len(programs),flush=True)
total=0
for h,v,mod in itertools.product((False,True),repeat=3):
 fails=[];bad=0;ok=0
 for s in programs:
  rows=s.split('\n');out=m.compile_text(s,naive_border=mod,nop_pattern=pat(h,v),construction=construction).splitlines();b=Graph(out,True,True,False);a=Graph(rows,h,v,mod);err=compare(a,b)
  assert len(out)==th*len(rows)+bh and all(len(row)==tw*max(map(len,rows))+bw for row in out)
  if err:fails.append((s,err))
  else:ok+=1
  if b.badwrap:bad+=1
 print('hrect,vrect,mod',(h,v,mod),'pass',ok,'fail',len(fails),'badwrap',bad,'examples',[(repr(s),e) for s,e in fails[:3]],flush=True)
 assert not fails and not bad
 total+=ok
print('Total independent equivalence comparisons:',total)
# Check that executable filler cannot affect the same program's reachable graph.
for s in ['뷰\n박\nx','뱌x차\n차\nx야하아\n우x','아야\n하','\n뷰하','유\n\n하']:
 for h,v,mod in itertools.product((False,True),repeat=3):
  a=Graph(s.split('\n'),h,v,mod)
  out=m.compile_text(s,naive_border=mod,nop_pattern=pat(h,v),nop_character='하',construction=construction).splitlines()
  b=Graph(out,True,True,True)
  assert compare(a,b) is None and not b.badwrap
print('Executable filler comparisons: 40 passed')
