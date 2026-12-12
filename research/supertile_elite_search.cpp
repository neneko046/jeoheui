// Fixed 17x17 obstacle-aware layout search. Heuristic, not a compiler.
#include <algorithm>
#include <array>
#include <chrono>
#include <fstream>
#include <iostream>
#include <random>
#include <vector>
#include <set>
#include <string>
using namespace std;
constexpr int N=17,C=N*N, M=32, INF=10000;
constexpr int DR[8]={1,0,-1,0,2,0,-2,0},DC[8]={0,1,0,-1,0,2,0,-2};
struct P{int r,c;}; P add(P p,int d){return {p.r+DR[d],p.c+DC[d]};} int mod(int x){return (x%N+N)%N;}int id(P p){return mod(p.r)*N+mod(p.c);}P pos(int x){return {x/N,x%N};}
struct L{array<int,M>x,m;};struct Net{P a,b,t;int low;};
int axis(int a,int b,int c){int v[3]={a,b,c};sort(v,v+3);int best=INF;for(int x=v[1]-1;x<=v[1]+1;x++)best=min(best,(abs(a-x)+1)/2+(abs(b-x)+1)/2+(abs(c-x)+1)/2);return best;}
int ix(int t,int d,int p){return 8*t+2*d+p;}
P target(const L& l,int t,int d,int p){int r=t/2+DR[d]*(p+1),c=t%2+DC[d]*(p+1);int a=(r%2+2)%2,b=(c%2+2)%2;P x=pos(l.x[ix(2*a+b,d,p)]);return {x.r+(r-a)/2*N,x.c+(c-b)/2*N};}
bool setup(const L& l,array<Net,M>& ns,array<int,C>& own,int& free){own.fill(-1);free=M;for(int x:l.x){if(own[x]!=-1)return false;own[x]=-2;}for(int t=0;t<4;t++)for(int d=0;d<4;d++)for(int p=0;p<2;p++){int j=ix(t,d,p),b=ix(t,(d+2)%4,p);Net a{add(pos(l.x[j]),l.m[j]),add(pos(l.x[b]),(l.m[b]+2)%4),target(l,t,d,p),0};for(P q:{a.a,a.b}){int x=id(q);if(own[x]!=-1&&own[x]!=j)return false;own[x]=j;}a.low=axis(a.a.r,a.b.r,a.t.r)+axis(a.a.c,a.b.c,a.t.c);free+=a.low;ns[j]=a;}return true;}
int tree(const Net& n,int j,const array<int,C>&own,int cap){int B=4*cap+1,K=B*B;int r0=n.t.r-2*cap,c0=n.t.c-2*cap;auto in=[&](P p){return p.r>=r0&&p.r<r0+B&&p.c>=c0&&p.c<c0+B;};auto code=[&](P p){return (p.r-r0)*B+p.c-c0;};int t=code(n.t);vector<unsigned char>allowed(K);for(int r=0;r<B;r++)for(int c=0;c<B;c++){int q=own[id({r+r0,c+c0})];allowed[r*B+c]=(q==-1||q==j||r*B+c==t);}
auto bfs=[&](P root){vector<short> d(K,cap+1);if(!in(root))return d;vector<int>q;q.reserve(K);int x=code(root);d[x]=0;q.push_back(x);for(size_t i=0;i<q.size();i++){x=q[i];int v=d[x]+1;if(v>cap)continue;int r=x/B,c=x%B;for(int k=0;k<8;k++){int a=r+DR[k],b=c+DC[k];if(a<0||a>=B||b<0||b>=B)continue;int y=a*B+b;if(allowed[y]&&d[y]>cap){d[y]=v;q.push_back(y);}}}return d;};
auto a=bfs(n.a),b=bfs(n.b),c=bfs(n.t);int best=cap+1;for(int k=0;k<K;k++)best=min(best,int(a[k]+b[k]+c[k]));return max(n.low,best);}
int bound(const array<Net,M>&ns,const array<int,C>& own,int free,int ceiling){if(free>ceiling)return free;int total=free;for(int j=0;j<M;j++){int cap=ns[j].low+ceiling-total;int v=tree(ns[j],j,own,cap);total+=v-ns[j].low;if(total>ceiling)return total;}return total;}
int main(int argc,char**argv){if(argc!=3)return 2;int seed=atoi(argv[1]),seconds=atoi(argv[2]);mt19937 rng(seed);vector<L> init;L l;while(cin>>l.x[0]>>l.m[0]){for(int i=1;i<M;i++)if(!(cin>>l.x[i]>>l.m[i]))return 2;for(int i=0;i<M;i++)if(l.x[i]<0||l.x[i]>=C||l.m[i]<0||l.m[i]>=4)return 2;init.push_back(l);}if(init.empty())return 2;auto end=chrono::steady_clock::now()+chrono::seconds(seconds);vector<pair<int,L>>pool;int best=320,valid=0,evals=0,trials=0;ofstream f(string("best_")+argv[1]+".txt");while(chrono::steady_clock::now()<end){l=trials<(int)init.size()?init[trials]:pool.empty()||rng()%20==0?init[rng()%init.size()]:pool[rng()%pool.size()].second;if(trials++>=(int)init.size()){int k=1+(rng()%4==0)+(rng()%8==0);while(k--){int i=rng()%M; if(rng()%3==0)l.m[i]=rng()%4;else{P p=add(pos(l.x[i]),rng()%8);int t=i/8;if(p.r>=0&&p.r<N&&p.c>=0&&p.c<N&&int(p.r>=N/2)==t/2&&int(p.c>=N/2)==t%2)l.x[i]=id(p);}}}array<Net,M> ns;array<int,C>own;int free;if(!setup(l,ns,own,free))continue;valid++;int ceiling=min(300,best+5);if(free>ceiling)continue;int s=bound(ns,own,free,ceiling);evals++;if(s>ceiling)continue;if(s<best){best=s;cerr<<"best "<<best<<" free "<<free<<" trials "<<trials<<" evals "<<evals<<"\n";f.seekp(0);f<<best<<" "<<free<<"\n";for(int i=0;i<M;i++)f<<l.x[i]<<" "<<l.m[i]<<"\n";f.flush();}bool dup=false;for(auto &v:pool)if(v.second.x==l.x&&v.second.m==l.m){dup=true;break;}if(!dup){pool.push_back({s,l});sort(pool.begin(),pool.end(),[](auto&a,auto&b){return a.first<b.first;});if(pool.size()>80)pool.pop_back();}}
ofstream elite(string("elite_")+argv[1]+".txt"); for(auto &v:pool){elite<<v.first<<"\n";for(int i=0;i<M;i++)elite<<v.second.x[i]<<" "<<v.second.m[i]<<"\n";} cerr<<"FINAL seed "<<seed<<" trials "<<trials<<" valid "<<valid<<" evals "<<evals<<" best "<<best<<"\n";return 0;}
