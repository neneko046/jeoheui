// Joint periodic passive routing prototype; no fences between logical cells.
// A conflict-free candidate still requires lifted-coordinate verification.
#include <bits/stdc++.h>
using namespace std;
int N,C;int dr[]={1,0,-1,0,2,0,-2,0},dc[]={0,1,0,-1,0,2,0,-2};
int step(int x,int m){return ((x/N+dr[m]+N)%N)*N+(x%N+dc[m]+N)%N;}
struct Net{vector<int> roots;int target;};
struct Case{vector<int> cuts;vector<pair<int,int>>ops;vector<Net>nets;};
using Path=vector<pair<int,int>>;
mt19937 rng;double rnd(){return rng()/4294967296.;}
int main(int argc,char**argv){
 if(argc!=4){cerr<<"usage: route size seed seconds < terminals.txt\n";return 2;}
 N=atoi(argv[1]);C=N*N;rng.seed(atoi(argv[2]));int sec=atoi(argv[3]);
 int cases;cin>>cases;if(!cases)return 2;
 vector<Case>all(cases);
 for(auto&l:all){
  l.cuts.resize(2*(18-N));for(int&x:l.cuts)cin>>x;
  for(int i=0;i<32;i++){int x,m;cin>>x>>m;l.ops.push_back({x,m});}
  for(int i=0;i<80;i++){int k,x;cin>>k;Net net;while(k--){cin>>x;net.roots.push_back(x);}cin>>net.target;l.nets.push_back(net);}
 }
 auto deadline=chrono::steady_clock::now()+chrono::seconds(sec);
 int best=INT_MAX,tries=0;vector<int>order(80);iota(order.begin(),order.end(),0);
 while(chrono::steady_clock::now()<deadline){
  int id=tries++%cases;auto&l=all[id];
  vector<int>owner(C,-1),use(C,0);vector<double>hist(C,0);vector<Path>paths(80);
  for(auto[x,m]:l.ops)owner[x]=-2;
  for(int j=0;j<80;j++)for(int x:l.nets[j].roots)if(x!=l.nets[j].target)owner[x]=j;
  for(int iter=0;iter<100&&chrono::steady_clock::now()<deadline;iter++){
   shuffle(order.begin(),order.end(),rng);bool ok=true;
   for(int j:order){
    for(auto[x,m]:paths[j])use[x]--;paths[j].clear();
    auto net=l.nets[j];shuffle(net.roots.begin(),net.roots.end(),rng);
    vector<int>tree(C,-2);tree[net.target]=-1;
    for(int root:net.roots){
     if(tree[root]!=-2)continue;
     vector<double>d(C,1e15);vector<int>prev(C,-1),pm(C,-1);
     priority_queue<pair<double,int>,vector<pair<double,int>>,greater<pair<double,int>>>q;
     d[root]=0;q.push({0,root});int end=-1;
     while(!q.empty()){
      auto[v,x]=q.top();q.pop();if(v!=d[x])continue;
      if(tree[x]!=-2){end=x;break;}
      for(int m=0;m<8;m++){
       int y=step(x,m);
       if(y!=net.target&&owner[y]!=-1&&owner[y]!=j)continue;
       double cost=tree[y]!=-2?0:1+(1+iter*.4)*use[y]+hist[y]+rnd()*.5;
       if(v+cost<d[y]){d[y]=v+cost;prev[y]=x;pm[y]=m;q.push({d[y],y});}
      }
     }
     if(end<0){ok=false;break;}
     while(end!=root){int x=prev[end];tree[x]=pm[end];paths[j].push_back({x,pm[end]});end=x;}
    }
    if(!ok)break;for(auto[x,m]:paths[j])use[x]++;
   }
   if(!ok)break;
   int conflicts=0,size=32;
   for(int x=0;x<C;x++){conflicts+=max(0,use[x]-1);size+=use[x];if(use[x]>1)hist[x]+=.4*(use[x]-1);}
   int score=conflicts*1000+size;
   if(score<best){best=score;cerr<<N<<" case "<<id<<" iter "<<iter<<" conflicts "<<conflicts<<" assignments "<<size<<"\n";}
   if(!conflicts){
    ofstream f("witness"+to_string(N)+".txt");f<<id<<"\n";
    for(int i=0;i<C;i++){int m=-1;for(auto[x,v]:l.ops)if(x==i)m=v+8;for(auto&p:paths)for(auto[x,v]:p)if(x==i)m=v;f<<m<<" ";}
    f<<"\n";return 0;
   }
  }
 }
 cerr<<"tries "<<tries<<" best "<<best<<"\n";
 return 1;
}
