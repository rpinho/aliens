#include <algorithm>
#include <array>
#include <cassert>
#include <cmath>
#include <cstdint>
#include <iostream>
#include <string>
#include <vector>
using std::sqrt;
using std::isfinite;
constexpr double pi2=6.28318530717958647692;
constexpr int N=17;
using V=std::array<double,N>;
double sq(double x){return x*x;}
struct RNG{
    uint64_t state;
    uint64_t bits(){
        uint64_t z=(state+=0x9e3779b97f4a7c15ULL);
        z=(z^(z>>30))*0xbf58476d1ce4e5b9ULL;
        z=(z^(z>>27))*0x94d049bb133111ebULL;
        return z^(z>>31);
    }
    double u(){return ((bits()>>12)+0.5)*0x1.0p-52;}
    double z(){return sqrt(3.)*(2*u()-1);}
    void normal(double& a,double& b){
        double r=sqrt(-2*std::log(u())),th=pi2*u();
        a=r*std::cos(th);b=r*std::sin(th);
    }
};
struct Sample{
    V t{},scan{},f[2]{},c[2][2]{};
    double sigma=.05,match=1.5,ef[2]={.01,.02};
};
enum Mode {STATIONARY,COLOC,STATIC,SHUFFLE,RANDOMPOS,MOVING,OFFSET,SCAN,LINK,FLIP,BOTH,DUP,ALIEN,STATICSCAN,NOISE,BARE,UNPAIRED,ALTERNATE,PARALLEL,PERP,SMOOTH};
struct Setting {
    std::string role,name;
    Mode mode;
    double radius=0,sigma=.05,amp=.06,match=1.5;
};
std::vector<Setting> grid(){
    std::vector<Setting> v={
        {"null","co_located",COLOC},{"null","static_blend",STATIC,1.5},{"null","shuffled_moment",SHUFFLE,1.5},
        {"injection","r2000",STATIONARY,2},{"injection","r2500",STATIONARY,2.5}};
    for(int r:{0,250,500,750,1000,1250,1500,1750,3000})
        v.push_back({"radius","r"+std::to_string(r),STATIONARY,r*.001});
    for(int s:{10,20,100,200}){
        for(int r:{0,500,1000,2000})
            v.push_back({"precision","s"+std::to_string(s)+"_r"+std::to_string(r),STATIONARY,r*.001,s*.001});
        v.push_back({"precision","s"+std::to_string(s)+"_co",COLOC,0,s*.001});
    }
    std::vector<Setting> rest={
        {"stress","weak",STATIONARY,1.5,.05,.03},{"stress","strong",STATIONARY,1.5,.05,.08},
        {"stress","uniform_disk",RANDOMPOS},{"stress","moving_90",MOVING},{"stress","co_moving_offset",OFFSET,1},
        {"nuisance","scan",SCAN},{"nuisance","flux_shift",LINK},{"nuisance","reverse_shift",FLIP},
        {"nuisance","flux_scan",BOTH},{"nuisance","duplicate",DUP},{"nuisance","random_pair",ALIEN,1.5},
        {"nuisance","static_scan",STATICSCAN,2.8},
        {"photometry","noise",NOISE},{"photometry","bare",BARE},{"photometry","unpaired",UNPAIRED},{"photometry","alternating",ALTERNATE},
        {"stress","parallel",PARALLEL,1},{"stress","perpendicular",PERP,1},{"stress","tight_match",STATIONARY,1.5,.05,.06,.75},
        {"stress","smooth",SMOOTH,1.5}};
    v.insert(v.end(),rest.begin(),rest.end());return v;
}
double epoch(int i){return -5+10.*i/(N-1);}
Sample simulate(const Setting& s,RNG& rng){
    auto mode=s.mode;
    double th=rng.u()*pi2,phi=rng.u()*pi2;
    if(mode==PARALLEL) th=rng.u()<.5?0:pi2/2;
    if(mode==PERP) th=rng.u()<.5?pi2/4:-pi2/4;
    double r=mode==RANDOMPOS?2.5*sqrt(rng.u()):s.radius;
    double vx=mode==MOVING?-.01:(mode==OFFSET?0:-.1);
    bool atstar=mode==COLOC||mode==SCAN||mode==LINK||mode==FLIP||mode==BOTH||mode==DUP||mode==ALIEN||mode==NOISE||mode==BARE||mode==UNPAIRED||mode==ALTERNATE;
    if(atstar)vx=0;
    double x0=r*std::cos(th),y0=r*std::sin(th);
    V z{},other{};
    std::array<int,N> perm{};
    for(int i=0;i<N;i++){
        z[i]=rng.z();other[i]=rng.z();perm[i]=i;
        if(mode==SMOOTH)z[i]=sqrt(2.)*std::sin(phi+pi2*i/N);
        if(mode==ALTERNATE)z[i]=(i%2)?-1:1;
        if(mode==NOISE)z[i]=0;
    }
    if(mode==SHUFFLE||mode==UNPAIRED)
        for(int i=N-1;i>0;i--) std::swap(perm[i],perm[int(rng.u()*(i+1))]);
    Sample d;d.sigma=s.sigma;d.match=s.match;
    for(int i=0;i<N;i++){
        double t=d.t[i]=epoch(i),scan=d.scan[i]=i%2?-1:1;
        double noise[2];rng.normal(noise[0],noise[1]);
        for(int b=0;b<2;b++){
            double amp=s.amp*(b?(mode==BARE?.62:2.):1.);
            double red=b?.6:.3,tot=b?1.22:1.3;
            int j=mode==UNPAIRED&&b?perm[i]:i;
            double f=tot+amp*z[j];
            d.f[b][i]=f+d.ef[b]*noise[b];
            double e[2];rng.normal(e[0],e[1]);
            for(int a=0;a<2;a++){
                double pos=a?y0:x0+vx*t;
                double m=(red+amp*z[i])*pos;
                if(mode==STATIC||mode==STATICSCAN)m=.5*red*pos;
                if(mode==SHUFFLE)m=red*pos+amp*z[perm[i]]*(a?y0:x0+vx*epoch(perm[i]));
                if(mode==ALIEN)m=amp*other[i]*pos;
                double c=m/f+d.sigma*e[a];
                if(a==0){
                    if(mode==SCAN||mode==BOTH||mode==STATICSCAN)c+=.1*scan;
                    if(mode==LINK||mode==BOTH)c+=.1*z[i];
                    if(mode==FLIP)c+=.1*z[i]*scan;
                }
                d.c[b][a][i]=c;
            }
            if(mode==DUP&&i%2){
                d.f[b][i]=d.f[b][i-1];
                for(int a=0;a<2;a++)d.c[b][a][i]=d.c[b][a][i-1];
            }
        }
    }
    return d;
}
double dot(const V& x,const V& y){double v=0;for(int i=0;i<N;i++)v+=x[i]*y[i];return v;}
V mul(const V& x,const V& y){V a;for(int i=0;i<N;i++)a[i]=x[i]*y[i];return a;}
struct Basis{
    V q[7]{};int n=0;
    V residual(V v)const{
        for(int j=0;j<n;j++){
            double a=dot(q[j],v);
            for(int i=0;i<N;i++)v[i]-=a*q[j][i];
        }
        return v;
    }
    bool add(V v){
        assert(n<7);
        V a=residual(v);double s=sqrt(dot(a,a));
        if(!(s>1e-9&&isfinite(s)))return false;
        for(int i=0;i<N;i++)q[n][i]=a[i]/s;
        n++;return true;
    }
    bool nuisance(const Sample& d,const V& w){
        return add(w)&&add(mul(w,d.t))&&add(mul(w,d.scan))&&add(mul(mul(w,d.scan),d.t));
    }
};
struct Decision{
    bool matched=false,red=false,A=false,B=false,X=false;
    double qa=0,qb=0,zx=0;
    int retained=0;
};
bool select(const Sample& d,V& mask,Decision& out){
    if(!(d.sigma>0&&d.match>0&&isfinite(d.sigma)&&isfinite(d.match)))return false;
    int plus=0,minus=0;
    for(int i=0;i<N;i++){
        for(int b=0;b<2;b++){
            if(!(d.f[b][i]>0&&isfinite(d.f[b][i])&&d.ef[b]>0&&isfinite(d.ef[b])))return false;
            for(int a=0;a<2;a++)if(!isfinite(d.c[b][a][i]))return false;
        }
        if(!isfinite(d.t[i])||std::abs(d.scan[i])!=1)return false;
        if(sq(d.c[1][0][i])+sq(d.c[1][1][i])<=sq(d.match)){
            mask[i]=1; if(d.scan[i]>0)plus++;else minus++;
        }
    }
    out.retained=plus+minus;
    if(plus<5||minus<5||plus+minus<12)return false;
    out.matched=true;Basis g;
    if(!g.nuisance(d,mask))return false;
    auto x=g.residual(mul(mask,d.f[0])),y=g.residual(mul(mask,d.f[1]));
    double xx=dot(x,x),yy=dot(y,y),xy=dot(x,y);
    out.red=xx>=.03*.03*out.retained&&xy>=xx&&xy>=.70*sqrt(xx*yy);
    return out.red;
}
V weights(const Sample& d,int b,int a,V mask,bool bound=false){
    for(int i=0;i<N;i++){
        double c=bound?3.:d.c[b][a][i];
        mask[i]/=sqrt(sq(d.f[b][i]*d.sigma)+sq(c*d.ef[b]));
    }
    return mask;
}
void modelA(const Sample& d,const V& mask,Decision& out){
    double chi=0;
    for(int a=0;a<2;a++){
        Basis g;
        auto w=weights(d,1,a,mask),x=mul(w,d.f[0]),y=mul(mul(w,d.f[1]),d.c[1][a]);
        if(!g.nuisance(d,w)||!g.add(x)||!g.add(mul(d.t,x)))return;
        chi+=sq(dot(y,g.q[4]))+sq(dot(y,g.q[5]));
    }
    out.qa=chi;out.A=isfinite(chi)&&chi>=20;
}
// Independent scan contrasts, computed by weighted scalar de-trending.
void modelB(const Sample& d,const V& mask,Decision& out){
    double z[2][2]{};
    for(int a=0;a<2;a++)for(int dir=0;dir<2;dir++){
        V w=weights(d,0,a,mask);
        double n=0,st=0,sx=0;
        for(int i=0;i<N;i++){
            if(d.scan[i]!=(dir?1:-1))w[i]=0;
            w[i]*=w[i];n+=w[i];st+=w[i]*d.t[i];sx+=w[i]*d.f[1][i];
        }
        if(!(n>0))return;
        double t0=st/n,x0=sx/n,tt=0,tx=0;
        for(int i=0;i<N;i++){
            tt+=w[i]*sq(d.t[i]-t0);tx+=w[i]*(d.t[i]-t0)*(d.f[1][i]-x0);
        }
        if(!(tt>0))return;
        double xx=0,xy=0;
        for(int i=0;i<N;i++){
            double residual=d.f[1][i]-x0-(tx/tt)*(d.t[i]-t0);
            xx+=w[i]*sq(residual);
            xy+=w[i]*residual*d.f[0][i]*d.c[0][a][i];
        }
        if(!(xx>1e-12))return;
        z[dir][a]=xy/sqrt(xx);
    }
    out.qb=.5*(sq(z[0][0]+z[1][0])+sq(z[0][1]+z[1][1]));
    out.B=isfinite(out.qb)&&out.qb>=14&&z[0][0]*z[1][0]+z[0][1]*z[1][1]>0
        &&sq(z[0][0])+sq(z[0][1])>=4&&sq(z[1][0])+sq(z[1][1])>=4;
}
void exclude(const Sample& d,const V& mask,Decision& out){
    auto w=weights(d,1,0,mask,true),x=mul(w,d.f[1]);
    V m{};
    for(int i=0;i<N;i++)m[i]=x[i]*(d.c[1][0][i]+.1*d.t[i]);
    Basis g;
    if(!g.nuisance(d,w)||!g.add(x)||!g.add(mul(mul(w,d.f[0]),d.t)))return;
    out.zx=dot(m,g.q[5]);out.X=isfinite(out.zx)&&std::abs(out.zx)>=3.5;
}
Decision measure(const Sample& d){
    V mask{};Decision out;
    if(select(d,mask,out)){
        modelA(d,mask,out);modelB(d,mask,out);exclude(d,mask,out);
    }
    return out;
}
#ifndef TEST
int main(int argc,char** argv){
    if(argc!=2)return 1;
    uint64_t seed=std::stoull(argv[1]);int index=0;
    for(auto& s:grid()){
        RNG rng{(seed<<32)|uint64_t(index++)};
        int n=0,red=0,a=0,b=0,both=0,x=0,neither=0,retain=0;
        for(int j=0;j<10000;j++){
            const auto d=measure(simulate(s,rng));
            n+=d.matched;red+=d.red;a+=d.A;b+=d.B;both+=d.A&&d.B;x+=d.X;
            neither+=d.red&&!d.A&&!d.X;retain+=d.retained;
        }
        std::cout<<seed<<','<<s.role<<','<<s.name<<",10000,"<<n<<','<<red<<','<<a<<','<<b<<','<<both<<','<<x<<','<<neither<<','<<retain<<'\n';
    }
}
#endif
