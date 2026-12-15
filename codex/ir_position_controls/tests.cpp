#define TEST
#include "pos.cpp"
#include <limits>
int main(){
    Sample d;
    assert(!measure(d).matched);
    for(int i=0;i<N;i++){
        d.t[i]=epoch(i);d.scan[i]=i%2?-1:1;
        double f=.06*(i%4<2?1:-1);
        d.f[0][i]=1.3+f;d.f[1][i]=1.22+2*f;
    }
    auto at=measure(d);
    assert(at.matched&&at.red&&!at.A&&!at.B);
    d.sigma=.01;
    for(int i=0;i<N;i++){
        for(int b=0;b<2;b++){
            double f=d.f[b][i],base=b?.62:1.;
            d.c[b][0][i]=(f-base)*(-.1*d.t[i])/f;
            d.c[b][1][i]=(f-base)*1.5/f;
        }
    }
    auto bg=measure(d);
    assert(bg.A&&bg.B&&std::abs(bg.zx)<1e-7);
    Sample stat=d;
    for(int i=0;i<N;i++)for(int b=0;b<2;b++){
        stat.c[b][0][i]=(.45-.01*d.t[i]+.02*d.scan[i])/d.f[b][i];
        stat.c[b][1][i]=0;
    }
    auto ts=measure(stat);assert(ts.qa<1e-9&&ts.qb<1e-9);
    for(int i=0;i<N;i++) if(i%2)d.c[0][1][i]*=-1;
    assert(!measure(d).B);
    d.match=.1;assert(!measure(d).matched);
    d.match=1.5;d.c[0][0][3]=std::numeric_limits<double>::quiet_NaN();assert(!measure(d).red);
    d=stat;d.scan.fill(1);assert(!measure(d).matched);
    d=stat;d.t.fill(1);assert(!measure(d).red);
    d=stat;d.sigma=-1;assert(!measure(d).matched);
    assert(grid().size()==54);
    std::cout<<"Selection, direction, drift, and degeneracy checks passed.\n";
}
