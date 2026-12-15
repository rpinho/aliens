#define TEST
#include "test_ir.cpp"
#include <cassert>
int main(){
    for(int t=4000;t<=5000;t+=5){
        assert(ratio(t)>0.618 && ratio(t)<0.641);
        for(int delta=300;delta<=1500;delta+=5){
            auto r=(B(4.6,t)-B(4.6,t-delta))/(B(3.4,t)-B(3.4,t-delta));
            assert(r>0 && r<ratio(t));
        }
    }
    assert(ratio(400)>6.38&&ratio(1000)>1.255&&ratio(1800)>cut&&ratio(2200)<cut);
    assert(ratio(1000)*std::pow(3.4/4.6,2)<cut);
    for(auto model:{projection,signs}){
        Curve x;
        assert(!model(x));
        for(int i=0;i<n;i++){x.x[i]=i%2?0.06:-0.06; x.y[i]=2*x.x[i];}
        assert(model(x));
        Curve shifted=x;
        for(int i=0;i<n;i++){shifted.x[i]+=4;shifted.y[i]+=8;}
        assert(model(shifted));
        shifted.c={0.01,0.01,1}; assert(!model(shifted));
        shifted.c={0,0.01,0}; assert(!model(shifted));
        shifted.c={0.01,0.01,0};
        shifted.x[3]=std::numeric_limits<double>::quiet_NaN();assert(!model(shifted));
        Curve single;
        single.x[10]=0.3;single.y[10]=0.6;assert(!model(single));
        for(int i=0;i<n;i++) x.y[i]=ratio(4300)*x.x[i];
        assert(!model(x));
        for(int i=0;i<n;i++) x.y[i]=cut*x.x[i];
        assert(!model(x));
        for(int i=0;i<n;i++) x.y[i]=0;
        assert(!model(x));
    }
    Curve pairs;
    for(int i=0;i<21;i++){pairs.x[2*i]=1;pairs.y[2*i]=2;}
    assert(signs(pairs));pairs.x[40]=0;assert(!signs(pairs));
    Random r1{17},r2{17},r3{17},r4{17};
    auto twin=generate(Interloper,r1),equal=generate(Scramble,r2);
    auto slow=generate(Slow,r3),phase=generate(Phase,r4);
    assert(slow.x==phase.x&&slow.y==phase.y);
    assert(twin.x!=equal.x&&twin.y!=equal.y);
    Random check{99};
    for(int t=0;t<Count;t++) assert(valid(generate(Case(t),check)));
    double xx=0,xy=0,yy=0;
    for(int i=0;i<200000;i++){
        double x=0,y=0;check.noise(x,y,{0.04,0.08,0.95});xx+=x*x;yy+=y*y;xy+=x*y;
    }
    assert(std::abs(xx/200000-0.0016)<0.00003);
    assert(std::abs(yy/200000-0.0064)<0.00012);
    assert(std::abs(xy/sqrt(xx*yy)-0.95)<0.002);
    std::cout<<"Analytic, generator, and classifier checks passed.\n";
}
