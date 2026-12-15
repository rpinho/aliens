// Diagnostic counterexamples constructed after seeing the original grid.
// These never alter the contest, thresholds, or scores.
#define TEST
#include "test_ir.cpp"
#include <cassert>
bool valid_orientation(Cov c){return c.b>cut*c.rho*c.a;}
int main(){
    const char* labels[]={"near_singular_star","repeated_noise_blocks","relative_flux_star","exact_slope_null","known95_pair","miss95_pair"};
    std::cout<<"scenario,hits,trials,with_orientation_check\n";
    for(int test=0;test<6;test++){
        Random rnd{(uint64_t(7919)<<32)|uint64_t(std::min(test,4))};
        int hits=0,vetted=0;
        for(int j=0;j<30000;j++){
            Curve d;
            double rs=ratio(4000+1000*rnd.uniform());
            if(test==0)d.c={0.01,0.007,0.999};
            if(test==1)d.c={0.01,0.01,0.90};
            if(test==2)d.c={0.01,0.01/rs,0};
            if(test>=4)d.c={0.04,0.08,0.95};
            for(int i=0;i<n;i++){
                double x=0,y=0;
                if(test==0||test==2||test==3){
                    x=0.05*rnd.unit();y=x*(test==0?rs:(test==2?1:cut));
                }
                rnd.noise(x,y,d.c);
                if(test==1&&i%8!=0){x=d.x[i-1];y=d.y[i-1];}
                d.x[i]=x;d.y[i]=y;
            }
            if(test==5)d.c={0.01,0.01,0};
            bool hit=projection(d);
            hits+=hit;vetted+=hit&&valid_orientation(d.c);
        }
        std::cout<<labels[test]<<','<<hits<<",30000,"<<vetted<<'\n';
        if(test==0) assert(hits>28500&&vetted==0);
        if(test==1) assert(hits>1500);
        if(test==2) assert(hits>9000);
        if(test==3) assert(hits<30);
        if(test==4) assert(hits<30);
        if(test==5) assert(hits>29000);
    }
}
