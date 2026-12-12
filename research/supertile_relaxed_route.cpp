// Heuristic variable-operation search in the anchor-free passive relaxation.
// The routing search uses lifted coordinates and scores periodic conflicts.
// No successful candidate is a complete compiler by itself.
#include <bits/stdc++.h>
#include <unistd.h>
using namespace std;
int N,C; int dr[]={1,0,-1,0,2,0,-2,0},dc[]={0,1,0,-1,0,2,0,-2};
struct P{int r,c; P operator+(P b)const{return {r+b.r,c+b.c};}};
P mv(int m){return {dr[m],dc[m]};}
int mod(int x){return (x%N+N)%N;}
int id(P p){return mod(p.r)*N+mod(p.c);}
P pos(int x){return {x/N,x%N};}
struct Layout{array<int,32>x,m;};
struct Net{array<P,2>roots;P target;};
using Path=vector<pair<int,int>>;
mt19937 rng;double rnd(){return rng()/4294967296.;}
int ix(int t,int d,int p){return 8*t+2*d+p;}
P target(Layout &l,int t,int d,int p){
 int r=t/2+dr[d]*(1+p),c=t%2+dc[d]*(1+p);
 int a=(r%2+2)%2,b=(c%2+2)%2;P x=pos(l.x[ix(a*2+b,d,p)]);
 return {x.r+(r-a)/2*N,x.c+(c-b)/2*N};
}
bool setup(Layout&l,vector<Net>&nets,vector<int>&owner){
 owner.assign(C,-1);nets.clear();
 for(int x:l.x){if(owner[x]!=-1)return false;owner[x]=-2;}
 for(int t=0;t<4;t++)for(int d=0;d<4;d++)for(int p=0;p<2;p++){
  int a=ix(t,d,p),b=ix(t,(d+2)%4,p);
  Net n{{pos(l.x[a])+mv(l.m[a]),pos(l.x[b])+mv((l.m[b]+2)%4)},target(l,t,d,p)};
  int j=nets.size();
  for(P x:n.roots){if(owner[id(x)]!=-1&&owner[id(x)]!=j)return false;owner[id(x)]=j;}
  nets.push_back(n);
 }
 return true;
}
int lb(vector<Net>&ns){
 int total=32;
 for(auto n:ns){
  int v=0;
  for(int a=0;a<2;a++){
   int x=a?n.roots[0].c:n.roots[0].r,y=a?n.roots[1].c:n.roots[1].r,z=a?n.target.c:n.target.r;
   int best=10000;
   for(int q=min({x,y,z});q<=max({x,y,z});q++)
    best=min(best,(abs(x-q)+1)/2+(abs(y-q)+1)/2+(abs(z-q)+1)/2);
   v+=best;
  }
  total+=v;
 }
 return total;
}
int blocked_bound(vector<Net>&ns,vector<int>&owner){
 int base=lb(ns),slack=C-base;if(slack<0)return base;
 int total=32;
 for(int j=0;j<32;j++){
  auto n=ns[j];vector<Net>one{n};int low=lb(one)-32,cap=low+slack;
  int L=4*cap+1,offr=n.target.r-2*cap,offc=n.target.c-2*cap,K=L*L;
  auto code=[&](P x){return (x.r-offr)*L+x.c-offc;};
  auto in=[&](P x){return x.r>=offr&&x.r<offr+L&&x.c>=offc&&x.c<offc+L;};
  auto bfs=[&](P root){
   vector<int>dist(K,cap+1),q;if(!in(root))return dist;
   int a=code(root);q.push_back(a);dist[a]=0;
   for(int k=0;k<(int)q.size();k++){
    int x=q[k],v=dist[x]+1;if(v>cap)continue;
    P p{x/L+offr,x%L+offc};
    for(int m=0;m<8;m++){
     P y=p+mv(m);if(!in(y))continue;int z=code(y);if(dist[z]<=cap)continue;
     if(z!=code(n.target)&&owner[id(y)]!=-1&&owner[id(y)]!=j)continue;
     dist[z]=v;q.push_back(z);
    }
   }
   return dist;
  };
  auto a=bfs(n.roots[0]),b=bfs(n.roots[1]),c=bfs(n.target);
  int best=cap+1;for(int k=0;k<K;k++)best=min(best,a[k]+b[k]+c[k]);
  total+=max(low,best);
 }
 return total;
}
bool route(Net net,int j,vector<int>&owner,vector<int>&use,vector<double>&hist,double pen,Path&out){
 int loR=min({net.roots[0].r,net.roots[1].r,net.target.r})-3,hiR=max({net.roots[0].r,net.roots[1].r,net.target.r})+3;
 int loC=min({net.roots[0].c,net.roots[1].c,net.target.c})-3,hiC=max({net.roots[0].c,net.roots[1].c,net.target.c})+3;
 int H=hiR-loR+1,W=hiC-loC+1,K=H*W;
 auto code=[&](P x){return (x.r-loR)*W+x.c-loC;};
 auto decode=[&](int x){return P{x/W+loR,x%W+loC};};
 vector<int>tree(K,-2),res(C,-1);
 tree[code(net.target)]=-1;res[id(net.target)]=code(net.target);
 out.clear();if(rnd()<.5)swap(net.roots[0],net.roots[1]);
 for(P root:net.roots){
  int a=code(root);if(tree[a]!=-2)continue;
  vector<double>dist(K,1e15);vector<int>prev(K,-1),pm(K,-1);
  priority_queue<pair<double,int>,vector<pair<double,int>>,greater<pair<double,int>>>q;
  dist[a]=0;q.push({0,a});int end=-1;
  while(!q.empty()){
   auto [v,x]=q.top();q.pop();if(v!=dist[x])continue;
   if(tree[x]!=-2){end=x;break;}
   P z=decode(x);
   for(int m=0;m<8;m++){
    P y=z+mv(m);if(y.r<loR||y.r>hiR||y.c<loC||y.c>hiC)continue;
    int k=code(y),i=id(y);
    if(res[i]>=0&&res[i]!=k)continue;
    if(tree[k]==-2&&owner[i]!=-1&&owner[i]!=j)continue;
    double cost=tree[k]!=-2?0:1+pen*use[i]+hist[i]+rnd()*.25;
    if(v+cost<dist[k]){dist[k]=v+cost;prev[k]=x;pm[k]=m;q.push({dist[k],k});}
   }
  }
  if(end<0)return false;
  while(end!=a){
   int x=prev[end],i=id(decode(x));
   if(res[i]>=0&&res[i]!=x)return false;
   res[i]=x;tree[x]=pm[end];out.push_back({i,pm[end]});end=x;
  }
 }
 return true;
}
struct Result{int conflict=999,size=999;vector<Path>paths;};
int score(Result&r){return r.conflict*1000+r.size;}
Result eval(vector<Net>&nets,vector<int>&owner,int iterations){
 vector<int>use(C),order(32);iota(order.begin(),order.end(),0);
 vector<double>hist(C);vector<Path>paths(32);Result best;
 for(int iter=0;iter<iterations;iter++){
  shuffle(order.begin(),order.end(),rng);bool ok=true;
  for(int j:order){
   for(auto[x,m]:paths[j])use[x]--;
   Path p;if(!route(nets[j],j,owner,use,hist,1+iter*.5,p)){ok=false;break;}
   paths[j]=move(p);for(auto[x,m]:paths[j])use[x]++;
  }
  if(!ok)break;
  int conf=0,size=32;
  for(int i=0;i<C;i++){conf+=max(0,use[i]-1);size+=use[i];if(use[i]>1)hist[i]+=.6*(use[i]-1);}
  if(conf*1000+size<score(best))best={conf,size,paths};
  if(!conf)break;
 }
 return best;
}
int main(int argc,char**argv){
 if(argc!=5){cerr<<"usage: relaxed_route size seed seconds route|free|blocked < ops.txt\n";return 2;}
 N=atoi(argv[1]);C=N*N;rng.seed(atoi(argv[2]));int seconds=atoi(argv[3]);string mode=argv[4];
 if(N<9||seconds<1||(mode!="route"&&mode!="free"&&mode!="blocked"))return 2;
 Layout initial;for(int i=0;i<32;i++)if(!(cin>>initial.x[i]>>initial.m[i])||initial.x[i]<0||initial.x[i]>=C||initial.m[i]<0||initial.m[i]>=4)return 2;
 auto end=chrono::steady_clock::now()+chrono::seconds(seconds);
 vector<pair<int,Layout>>pool;int best=9999999,trials=0,valid=0,minbound=999999;
 int poolsize=mode=="free"?50:mode=="blocked"?30:20;
 while(chrono::steady_clock::now()<end){
  Layout l=pool.empty()||rnd()<(mode=="free"?.02:.08)?initial:pool[rng()%pool.size()].second;
  if(trials++){
   int k=1+(rng()%3==0)+(rng()%6==0);
   while(k--){
    int i=rng()%32;
    if(rnd()<.3)l.m[i]=rng()%4;
    else{
     P x=pos(l.x[i])+mv(rng()%8);int t=i/8;
     if(x.r>=0&&x.r<N&&x.c>=0&&x.c<N&&int(x.r>=N/2)==t/2&&int(x.c>=N/2)==t%2)l.x[i]=id(x);
    }
   }
  }
  vector<Net>ns;vector<int>own;if(!setup(l,ns,own))continue;valid++;
  int b=lb(ns);if(b<minbound){minbound=b;cerr<<"bound "<<b<<"\n";}
  Result r;int s=b;
  if(mode=="route"){r=eval(ns,own,15);s=score(r);if(s>=999999)continue;}
  else if(mode=="blocked")s=blocked_bound(ns,own);
  else if(b<=C+3&&valid%16==0){
   r=eval(ns,own,25);
   if(r.conflict<999)cerr<<"route "<<r.conflict<<" "<<r.size<<" bound "<<b<<"\n";
  }
  if(s<best){
   best=s;
   cerr<<"best "<<s<<" free "<<b<<" valid "<<valid<<" trials "<<trials<<"\n";
   ofstream f("relaxed_"+mode+"_"+to_string(N)+"_"+to_string(getpid())+".txt");
   for(int i=0;i<32;i++)f<<l.x[i]<<" "<<l.m[i]<<"\n";
   if(mode=="route"){
    for(auto&p:r.paths){f<<p.size();for(auto[x,m]:p)f<<" "<<x<<" "<<m;f<<"\n";}
    if(!r.conflict)return 0;
   }
  }
  bool dup=false;for(auto&kv:pool)if(kv.second.x==l.x&&kv.second.m==l.m){dup=true;break;}
  if(!dup){
   pool.push_back({s,l});sort(pool.begin(),pool.end(),[](auto&a,auto&b){return a.first<b.first;});
   if((int)pool.size()>poolsize)pool.resize(poolsize);
  }
 }
 cerr<<"valid "<<valid<<" trials "<<trials<<" best "<<best<<"\n";return 1;
}
