import json,os,sys,urllib.request,urllib.error
D=[(-1,-1),(-1,1),(1,-1),(1,1)]
RC=[(i//4,(i%4)*2+(i//4)%2)for i in range(32)]
IX={r:i for i,r in enumerate(RC)}
PD={1:(2,3),-1:(0,1),2:(0,1,2,3),-2:(0,1,2,3)}
ST=[[[]for _ in range(5)]for _ in range(32)]
JP=[[[]for _ in range(5)]for _ in range(32)]
for i,(r,c)in enumerate(RC):
 for d,(dr,dc)in enumerate(D):
  r1,c1=r+dr,c+dc
  if(r1,c1)not in IX:continue
  r2,c2=r+2*dr,c+2*dc
  for p in(1,-1,2,-2):
   if d in PD[p]:
    ST[i][p+2].append(IX[(r1,c1)])
    if(r2,c2)in IX:JP[i][p+2].append((IX[(r1,c1)],IX[(r2,c2)]))
SQ=["abcdefgh"[c]+str(r+1)for r,c in RC]
MP=[5,5,5,5,2,3,3,2,3,5,5,3,6,8,8,6,8,10,10,8,11,13,13,11,17,19,19,17,0,0,0,0]
KP=[0,2,2,0,2,6,6,2,4,9,9,4,4,10,10,4,4,10,10,4,4,9,9,4,2,6,6,2,0,2,2,0]
VT=[[-(290+KP[31-i]),-(100+MP[31-i]),0,100+MP[i],290+KP[i]]for i in range(32)]
INF=10**7
B=[12500]
ND=[0]
TT={}
def jp(b,i,p,path,caps,out):
 grew=False
 for mid,land in JP[i][p+2]:
  q=b[mid]
  if q==0 or(q>0)==(p>0)or b[land]!=0:continue
  grew=True
  b[i]=0;b[mid]=0;b[land]=p
  path.append(land);caps.append(mid)
  r=RC[land][0]
  if abs(p)==1 and(r==7 if p>0 else r==0):out.append((tuple(path),tuple(caps)))
  else:jp(b,land,p,path,caps,out)
  path.pop();caps.pop()
  b[i]=p;b[mid]=q;b[land]=0
 if not grew and caps:out.append((tuple(path),tuple(caps)))
def gen(b,s):
 mine=[(i,b[i])for i in range(32)if b[i]and(b[i]>0)==(s>0)]
 caps=[]
 for i,p in mine:jp(b,i,p,[i],[],caps)
 if caps:return caps
 mv=[]
 for i,p in mine:
  for to in ST[i][p+2]:
   if b[to]==0:mv.append(((i,to),()))
 return mv
def app(b,mv,s):
 path,caps=mv
 nb=b[:]
 p=nb[path[0]]
 nb[path[0]]=0
 for c in caps:nb[c]=0
 if abs(p)==1 and RC[path[-1]][0]==(7 if p>0 else 0):p=2*s
 nb[path[-1]]=p
 return nb
def ev(b):
 return sum(VT[i][b[i]+2]for i in range(32))
def sr(b,s,dep,a,be,nc,ply):
 ND[0]+=1
 if ND[0]>B[0]:return s*ev(b)
 mv=gen(b,s)
 if not mv:return-100000+ply
 if nc>=40:return 0
 q=False
 if dep<=0:
  if not mv[0][1]:return s*ev(b)
  dep=0;q=True
 key=None;ttm=None
 if not q:
  key=(bytes(v+2 for v in b),s,nc//8)
  h=TT.get(key)
  if h:
   ttm=h[2]
   if h[0]>=dep:
    if h[3]==0:return h[1]
    if h[3]==1 and h[1]>=be:return h[1]
    if h[3]==2 and h[1]<=a:return h[1]
 mv.sort(key=lambda m:(len(m[1]),1 if abs(b[m[0][0]])==1 and RC[m[0][-1]][0]in(0,7)else 0),reverse=True)
 if ttm in mv:mv.remove(ttm);mv.insert(0,ttm)
 best=-INF;bm=mv[0];a0=a
 for m in mv:
  nb=app(b,m,s)
  v=-sr(nb,-s,0 if q else dep-1,-be,-a,0 if m[1]else nc+1,ply+1)
  if v>best:best=v;bm=m
  if best>a:a=best
  if a>=be:break
 if key is not None and ND[0]<=B[0]:TT[key]=(dep,best,bm,1 if best>=be else 2 if best<=a0 else 0)
 return best
def choose(b,s,nc,spent=0):
 mv=gen(b,s)
 if len(mv)==1:return mv[0]
 pc=32-b.count(0)
 f=0.67 if pc>18 else 2.2 if pc<=10 else 1.0
 if spent>800:f*=0.4
 elif spent>500:f*=0.6
 B[0]=int(12500*f)
 TT.clear()
 bm=mv[0];dep=1
 while dep<=24:
  ND[0]=0;a=-INF;cur=bm
  for m in mv:
   nb=app(b,m,s)
   v=-sr(nb,-s,dep-1,-INF,-a,0 if m[1]else nc+1,1)
   if v>a:a=v;cur=m
   if ND[0]>B[0]:break
  if ND[0]<=B[0]:bm=cur;mv=[bm]+[m for m in mv if m!=bm]
  else:break
  if a>90000:break
  dep+=1
 return bm
def parse(pos):
 t=pos.split()
 b=[{"b":1,"B":2,"w":-1,"W":-2}.get(ch,0)for ch in t[0]]
 return b,1 if t[1]=="b"else-1,int(t[2])if len(t)>2 else 0
def main():
 url=os.environ.get("MAKEFUN_ENV_URL")or sys.exit("MAKEFUN_ENV_URL is not set")
 def post(path,body):
  req=urllib.request.Request(url+path,data=json.dumps(body).encode(),headers={"content-type":"application/json"})
  try:
   with urllib.request.urlopen(req)as res:return json.load(res)
  except urllib.error.HTTPError as e:sys.exit(f"{path}: HTTP {e.code} {e.read().decode(errors='replace')}")
 spent=[0]
 while True:
  g=post("/game",{})
  if g["status"]=="done":break
  while g["status"]=="your_move":
   b,s,nc=parse(g["position"])
   m=choose(b,s,nc,spent[0]);spent[0]+=1
   g=post("/move",{"game":g["game"],"move":"".join(SQ[i]for i in m[0])})
 print(g.get('wins'),g.get('draws'),g.get('losses'),file=sys.stderr)
if __name__=="__main__":main()
