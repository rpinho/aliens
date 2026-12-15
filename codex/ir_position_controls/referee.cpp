#define TEST
#include "pos.cpp"
struct Result{bool matched=false,red=false,C=false,Y=false;};
Result predict(const Sample& d){
    V mask{};Decision out;
    if(!select(d,mask,out))return {out.matched,false,false,false};
    modelA(d,mask,out);
    double p=1,df=out.retained-6;
    for(int a=0;a<2;a++){
        auto w=weights(d,1,a,mask),x=mul(w,d.f[0]),y=mul(mul(w,d.f[1]),d.c[1][a]);
        Basis g;
        if(!g.nuisance(d,w)||!g.add(x)||!g.add(mul(d.t,x)))return {true,true,false,false};
        V residual=g.residual(y);
        double rss=dot(residual,residual);
        double added=sq(dot(y,g.q[4]))+sq(dot(y,g.q[5]));
        if(added>0)p=std::min(p,std::pow(rss/(rss+added),df/2));
    }
    auto f=mul(mask,d.f[1]);V m{};Basis g;
    for(int i=0;i<N;i++)m[i]=f[i]*(d.c[1][0][i]+.1*d.t[i]);
    bool y=false;
    if(g.nuisance(d,mask)&&g.add(f)&&g.add(mul(mul(mask,d.f[0]),d.t))){
        V e=g.residual(m);
        double rss=dot(e,e);
        if(rss>0)y=sq(dot(m,g.q[5]))*df>=16*rss;
    }
    return {true,true,out.A&&p<=.001,y};
}
std::vector<Setting> second(){
    auto v=grid();
    v.push_back({"attack","match_scan",STATICSCAN,2.8,.05,.06,.75});
    v.push_back({"attack","paired_bias",SCAN});
    v.push_back({"attack","bias_only",SCAN,0,.05,0});
    v.push_back({"attack","exact_instrument_twin",STATIONARY,1});
    for(int s:{5,15,30,40,75}){
        v.push_back({"precision","s"+std::to_string(s)+"_co",COLOC,0,s*.001});
        v.push_back({"precision","s"+std::to_string(s)+"_r0",STATIONARY,0,s*.001});
    }
    for(int s:{20,100})for(int r:{750,1250,1750}){
        v.push_back({"precision","s"+std::to_string(s)+"_r"+std::to_string(r),STATIONARY,r*.001,s*.001});
    }
    return v;
}
void twins(){
    // Fixed sky sources at +-1 arcsec. The star stays within the segment.
    RNG rng{7927};
    for(int n=0;n<10000;n++){
        double s=.1*epoch(n%N),red=.3+.06*rng.z();
        double left=.5*(1-s)*red,right=.5*(1+s)*red;
        assert(left>0&&right>0);
        assert(std::abs(left+right-red)<1e-12);
        assert(std::abs((-1-s)*left+(1-s)*right)<1e-12);
    }
}
int main(int argc,char** argv){
    if(argc!=2)return 1;
    twins();
    uint64_t seed=std::stoull(argv[1]);int index=0;
    for(auto& s:second()){
        RNG rng{(seed<<32)|uint64_t(index++)};
        int matched=0,red=0,c=0,y=0,both=0;
        for(int j=0;j<10000;j++){
            auto sample=simulate(s,rng);
            if(s.name=="paired_bias"||s.name=="bias_only"){
                for(int b=0;b<2;b++)for(int i=0;i<N;i++)sample.f[b][i]+=(b?.12:.06)*sample.scan[i];
            }
            auto d=predict(sample);
            matched+=d.matched;red+=d.red;c+=d.C;y+=d.Y;both+=d.C&&d.Y;
        }
        std::cout<<seed<<','<<s.role<<','<<s.name<<",10000,"<<matched<<','<<red<<','<<c<<','<<y<<','<<both<<'\n';
    }
}
