#include <algorithm>
#include <array>
#include <cmath>
#include <cstdint>
#include <iostream>
#include <limits>
#include <stdexcept>
#include <string>
using std::isfinite;
using std::sqrt;
constexpr double cut=0.80, tau=6.28318530717958647692;
constexpr int n=48;
using Band=std::array<double,n>;
struct Cov {double a=0.01,b=0.01,rho=0;};
struct Curve {Band x{}, y{}; Cov c{};};
double B(double wavelength,double t){
    return 1/(wavelength*wavelength*wavelength*std::expm1(14387.77/wavelength/t));
}
double ratio(double t){return B(4.6,t)/B(3.4,t);}
bool valid(const Curve& d){
    auto c=d.c;
    if(!(c.a>0 && c.b>0 && isfinite(c.a) && isfinite(c.b) && std::abs(c.rho)<1)) return false;
    for(int i=0;i<n;i++) if(!(isfinite(d.x[i])&&isfinite(d.y[i]))) return false;
    return true;
}
bool projection(const Curve& d){
    if(!valid(d)) return false;
    double a=d.c.a,b=d.c.b,k=d.c.rho*a*b;
    // The positive determinant of Sigma cancels from the statistic.
    double p=b*b-cut*k,q=cut*a*a-k,s=b*b+cut*cut*a*a-2*cut*k;
    if(!(s>0)) return false;
    double mx=0,my=0;
    for(int i=0;i<n;i++){mx+=d.x[i]-d.x[0];my+=d.y[i]-d.y[0];}
    mx/=n;my/=n;
    double uu=0,uv=0,xx=0,yy=0,xy=0,lx=0,ly=0;
    for(int i=0;i<n;i++){
        double x=(d.x[i]-d.x[0])-mx,y=(d.y[i]-d.y[0])-my;
        double u=p*x+q*y,v=y-cut*x;
        uu+=u*u; uv+=u*v;
        xx+=x*x; yy+=y*y; xy+=x*y;
        lx=std::max(lx,x*x); ly=std::max(ly,y*y);
    }
    if(!(uu>0 && xx>0 && yy>0 && isfinite(uu) && isfinite(xx) && isfinite(yy))) return false;
    double z=uv/sqrt(uu*s),r=xy/sqrt(xx*yy);
    return isfinite(z)&&isfinite(r)&&z>=4 && r>=0.65 && lx<=0.30*xx && ly<=0.30*yy;
}
bool signs(const Curve& d){
    if(!valid(d)) return false;
    int count=0;
    for(int i=1;i<n;i+=2){
        double x=d.x[i]-d.x[i-1],y=d.y[i]-d.y[i-1],v=y-cut*x;
        if(!isfinite(x)||!isfinite(y)||!isfinite(v)) return false;
        count+=(x>0&&v>0)||(x<0&&v<0);
    }
    return count>=21;
}
struct Random {
    uint64_t state;
    // SplitMix64. Use explicit uniform conversion and Box-Muller for reproducibility.
    uint64_t bits(){
        uint64_t z=(state+=0x9e3779b97f4a7c15ULL);
        z=(z^(z>>30))*0xbf58476d1ce4e5b9ULL;
        z=(z^(z>>27))*0x94d049bb133111ebULL;
        return z^(z>>31);
    }
    double uniform(){return ((bits()>>12)+0.5)*0x1.0p-52;}
    double unit(){return sqrt(3.0)*(2*uniform()-1);}
    void noise(double& x,double& y,Cov c){
        double radius=sqrt(-2*std::log(uniform())),angle=tau*uniform();
        double a=radius*std::cos(angle),b=radius*std::sin(angle);
        x+=c.a*a; y+=c.b*(c.rho*a+sqrt(1-c.rho*c.rho)*b);
    }
};
enum Case {
    Noise, Bare, Star, Spots, Scramble, Pair, CorrNoise, CorrStar,
    Cold, Warm, CorrDust,
    Weak005, Weak010, Weak020, Weak030, Hot12, Hot15, Hot18, Beta2, Heating, Mix05, Mix10, Slow, Lag,
    Interloper, Gain, Glitch1, Glitch4, Known95, Miss95, Miss70, Systematic, Phase, Screen, Count
};
const char* names[Count]={
    "noise","bare_star","star_constant_red","spots_constant_red","scrambled","independent_pair","rho90_noise","rho90_star",
    "dust400_700","dust700_1000","dust_rho70",
    "rms005","rms010","rms020","rms030","dust1200","dust1500","dust1800","dust1000_beta2","temperature","mix05","mix10","one_cycle","quarter_lag",
    "red_interloper","common_gain","glitch1","glitch4","known95","miss95","miss70","shared_systematic","same_phase","attenuation"
};
Curve generate(Case t, Random& rng){
    Curve d;
    Cov noise;
    if(t==CorrNoise || t==CorrStar) noise.rho=0.90;
    if(t==CorrDust) noise.rho=0.70;
    if(t==Known95 || t==Miss95 || t==Miss70) noise={0.04,0.08,t==Miss70?0.70:0.95};
    if(t!=Miss95 && t!=Miss70) d.c=noise;
    double star=4000+1000*rng.uniform(),spot=star-(300+1200*rng.uniform());
    double rs=ratio(star),dust=400+600*rng.uniform();
    if(t==Cold) dust=400+300*rng.uniform();
    if(t==Warm) dust=700+300*rng.uniform();
    if(t>=Hot12 && t<=Hot18) dust=1200+300*(t-Hot12);
    if(t==Beta2 || t==Heating) dust=1000;
    double rd=ratio(dust);
    if(t==Beta2) rd*=std::pow(3.4/4.6,2);
    double ax=1-B(3.4,spot)/B(3.4,star),ay=rs-B(4.6,spot)/B(3.4,star);
    double x0=t==Bare?1:1.25,y0=t==Bare?rs:rs+0.25*rd;
    double rms=0.05,phase=tau*rng.uniform();
    if(t>=Weak005 && t<=Weak030){
        const double amplitudes[]={0.005,0.01,0.02,0.03};
        rms=amplitudes[t-Weak005];
    }
    for(int i=0;i<n;i++){
        double x=x0,y=y0,w=rng.unit(),f=rms*w;
        switch(t){
        case Noise: case CorrNoise: case Known95: case Miss95: case Miss70: break;
        case Bare: case Star: case CorrStar: x+=f;y+=rs*f;break;
        case Spots: {double cover=0.5*rng.uniform(); x-=ax*cover;y-=ay*cover;break;}
        case Pair: x+=f;y+=rd*rms*rng.unit();break;
        case Gain: x*=1+f;y*=1+f;break;
        case Glitch1: case Glitch4: if(i<(t==Glitch1?1:4)){x+=0.3;y+=0.6;} break;
        case Systematic: x+=0.025*w;y+=0.05*w;break;
        case Phase: case Slow: case Lag: {
            double a=phase+tau*i/n;
            x+=sqrt(2.0)*rms*std::sin(a);y+=rd*sqrt(2.0)*rms*std::sin(a-(t==Lag?tau/4:0));break;}
        case Screen: {double a=0.3*rng.uniform();x+=std::expm1(-a); y+=rs*std::expm1(-1.5*a); break;}
        case Mix05: case Mix10: {
            double s=(t==Mix05?0.05:0.10)*rng.unit();x+=f+s;y+=rd*f+rs*s;break;}
        case Heating: {
            double temp=950+100*rng.uniform();
            x=1+0.25*B(3.4,temp)/B(3.4,1000);y=rs+0.25*B(4.6,temp)/B(3.4,1000);break;}
        case Scramble: case Cold: case Warm: case CorrDust: case Interloper:
        case Weak005: case Weak010: case Weak020: case Weak030:
        case Hot12: case Hot15: case Hot18: case Beta2:
            x+=f;y+=rd*f;break;
        default: throw std::runtime_error("unknown generator");
        }
        d.x[i]=x;d.y[i]=y;
    }
    if(t==Scramble)
        for(int i=n-1;i>0;i--) std::swap(d.y[i],d.y[int(rng.uniform()*(i+1))]);
    for(int i=0;i<n;i++) rng.noise(d.x[i],d.y[i],noise);
    return d;
}
#ifndef TEST
int main(int argc,char** argv){
    if(argc!=3 || (std::string(argv[1])!="A"&&std::string(argv[1])!="B"))return 1;
    bool (*model)(const Curve&)=std::string(argv[1])=="A"?projection:signs;
    uint64_t seed=std::stoull(argv[2]);
    for(int t=0;t<Count;t++){
        auto role=t<Cold?"control":t<Weak005?"injection":t<Interloper?"stress":"contaminant";
        Random rng{(seed<<32)|uint64_t(t)};
        int hits=0;
        for(int trial=0;trial<10000;trial++){
            Curve unlabeled=generate(Case(t),rng);
            hits+=model(unlabeled);
        }
        std::cout<<argv[1]<<','<<seed<<','<<role<<','<<names[t]<<','<<hits<<",10000\n";
    }
}
#endif
