// Metres, seconds. Pin the hoist and advect the free sheet in the local
// x/y frame of the flagpole. Driven PBD, not a CFD or self-contact solve.
// Called by flag_bake.py. The caller supplies gust and direction at 96 Hz.
#include <cmath>
#include <vector>
#include <cstdio>
#include <cstdlib>
#include <algorithm>
using namespace std;
struct V {
    float x,y,z;
    V operator+(V b)const{return {x+b.x,y+b.y,z+b.z};}
    V operator-(V b)const{return {x-b.x,y-b.y,z-b.z};}
    V operator*(float k)const{return {x*k,y*k,z*k};}
    float dot(V b)const{return x*b.x+y*b.y+z*b.z;}
    V cross(V b)const{return {y*b.z-z*b.y,z*b.x-x*b.z,x*b.y-y*b.x};}
    float length()const{return sqrtf(dot(*this)+1e-14f);}
};
const float tau=6.28318530718f;
int main(int argc,char** argv){
    if(argc!=9)return 1;
    int W=atoi(argv[1]),H=atoi(argv[2]),N=W*H,F=atoi(argv[3]),skip=atoi(argv[4]);
    float phase=atof(argv[5]),dt=1.f/96.f,l=2.88f/(W-1),scale=atof(argv[6]);
    FILE *wind=fopen(argv[7],"rb"),*out=fopen(argv[8],"wb");
    if(!wind || !out)return 2;
    vector<V> p(N),prev(N),goal(N),next(N),sim(N);
    vector<float> inv(N,1.f);
    for(int i=0;i<N;i++)inv[i]=(i%W==0?0.f:(i%W==W-1 || i<W || i>=N-W?.78f:1.f));
    auto project=[&](int i,int j,float r,float k,bool cable=false){
        V d=p[j]-p[i];float d2=d.dot(d);
        if((cable && d2<=r*r) || d2<1e-13f)return;
        V corr=d*((1.f-r/sqrtf(d2))*k/(inv[i]+inv[j]+1e-8f));
        p[i]=p[i]+corr*inv[i];
        p[j]=p[j]-corr*inv[j];
    };
    for(int f=0;f<F;f++){
        float g,heading;
        if(fread(&g,4,1,wind)!=1 || fread(&heading,4,1,wind)!=1)return 3;
        float t=f*dt;
        phase+=tau*dt*(.741f+.76f*g+.077f*sinf(2.38f*t));
        float A=phase+.312f*sinf(phase*.291f)+.172f*cosf(t*2.67f);
        float B=phase*1.873f+.925f*sinf(phase*.159f)+.6f;
        float C=phase*3.39f+.49f*cosf(phase*.429f);
        float twist=.27f*sinf(.73f*A)+.17f*sinf(.639f*B-.7f);
        float curl=1.14f*sinf(B-.79f)+.58f*cosf(1.03f*C+.4f);
        float down=.019f+.467f*(1.f-g)*(1.f-g);
        float ripple=.65f+.61f*g;
        V along={cosf(heading),sinf(heading),0};
        V across={-along.y,along.x,0},vertical={0,0,1};
        float channel=.24f*sinf(.73f*A)+.155f*cosf(B);
        for(int y=0;y<H;y++){
            float v=float(y)/(H-1),vz=(v-.5f)*1.92f;
            V mid={.093f,0,vz};
            int base=y*W;
            goal[base]=mid;
            for(int x=1;x<W;x++){
                float u=float(x)/(W-1),u2=u*u,u4=u2*u2;
                float a=9.14f*u-A+.35f*(v-.5f)+twist*v;
                float b=16.83f*u-B+.17f*sinf(4.7f*v+.72f*A)+.74f*v;
                float c=29.71f*u-C+2.63f*v+.72f*sinf(4.83f*v-.94f*B);
                // The wake convects faster than the material. Several
                // coherent wave families, not an independently shaken edge.
                float yaw=(.113f+.48f*u)*sinf(a)
                         +(.092f+.19f*u)*sinf(b)
                         +(.018f+.189f*u2)*cosf(c)
                         +.25f*u4*sinf(44.17f*u-4.651f*A+4.3f*v)
                         +u4*u4*u4*(curl*.65f+.98f*sinf(8.64f*v-.961f*C+.27f*sinf(b)));
                yaw*=ripple;
                float tilt=-down*(.77f+.59f*u)+.114f*cosf(a+.52f)
                          +.047f*sinf(b+1.f)+.14f*u4*cosf(c-4.16f*v)+.19f*u4*sinf(8*v-C);
                float cp=cosf(tilt);
                mid=mid+(along*(cp*cosf(yaw))+across*(cp*sinf(yaw))+vertical*sinf(tilt))*l;
                // Converging diagonal stress folds start at both clips.
                // A slight gather at the sleeve breaks up the straight rib.
                float fan=0;
                for(int j=0;j<2;j++){
                    float h=j==1?1-v:v, d=h-u*(.41f+.062f*sinf(.486f*A+j));
                    float z=d/(.08f+.325f*u);
                    float shape=expf(-.64f*z*z-2.04f*u);
                    fan+=shape*(.037f*sinf(71.f*d/(1+2.14f*u)+.41f*sinf(a+j))
                              +.021f*sinf(108.f*d/(1+1.88f*u)-.52f*sinf(.61f*B+j)));
                }
                float crease=.012f*sinf(49.3f*v-9*u+.99f*cosf(3.96f*v+a))
                             +.021f*sinf(22.44f*v-10*u+1.29f*sinf(4.2f*v+a))
                             +.014f*cosf(30.7f*v+5.81f*u+.77f*cosf(b+2*v));
                float flap=(.043f*sinf(14.9f*v+12.2f*u-B)
                            +.017f*sinf(29.27f*v+18.4f*u-C))*(u2+.12f);
                float edge=expf(-15.f*min(1.f-v,v));
                float tremor=.039f*(.41f+u2)*sinf(29.7f*u-C+6.48f*v)
                            +.012f*cosf(56.1f*u-4.74f*A+7.2f*v);
                float lateral=(1.f-expf(-u*23.f))*(fan+crease+flap+edge*tremor)
                             +.093f*channel*vz*u;
                goal[base+x]=mid+across*lateral+vertical*((v>.5f?-1:1)*edge*u2*.026f*cosf(c));
            }
        }
        if(f==0){p=goal;prev=goal;}
        V flow=along*((3.17f+4.83f*g)/scale);
        for(int i=0;i<N;i++){
            int x=i%W;
            if(!x){next[i]=goal[i];continue;}
            V dx=p[i+(x<W-1)]-p[i-1];
            V dz=p[i+(i<N-W?W:0)]-p[i-(i>=W?W:0)];
            V nor=dx.cross(dz);nor=nor*(1.f/nor.length());
            V delta=p[i]-prev[i];
            float vn=clamp((flow-delta*(1.f/dt)).dot(nor),-7.f,7.f);
            float u=float(x)/(W-1);
            float k=483.f+336.f*(1-u)+153.f*g;
            // Mass-normalized forcing, gravity and quadratic normal drag.
            V a=(goal[i]-p[i])*k+nor*(1.15f*vn*fabsf(vn))+V{0,0,-9.81f/scale};
            next[i]=p[i]+delta*.79f+a*(dt*dt);
        }
        prev.swap(p);p.swap(next);
        const bool output=(f>=skip && (f-skip)%4==0);
        for(int it=0;it<(output?32:4);it++){
            if(it==4)sim=p;
            if(it==0 || it==3 || it==7 || it==13 || it==22){
                // Long range upper bounds accelerate strain propagation.
                for(int d:{32,12,4})for(int y=0;y<H;y++)for(int x=1;x<W;x++){
                    int i=y*W+x;
                    if(x>=d)project(i-d,i,d*l*1.001f,.79f,true);
                    if(y>=d)project(i-d*W,i,d*l*1.001f,.79f,true);
                }
            }
            bool rev=(it&1)!=0;
            for(int y0=0;y0<H;y0++)for(int x0=1;x0<W;x0++){
                int x=rev?W-x0:x0,y=rev?H-1-y0:y0;
                int i=y*W+x;
                if(y>0){
                    float shear=it<4?.55f:(it<25?.312f:.065f);
                    project(i-W-1,i,1.41421356f*l,shear);
                    project(i-W,i-1,1.41421356f*l,shear);
                    project(i-W,i,l,it<4?.985f:1.204f);
                }
                project(i-1,i,l,it<4?.985f:1.204f);
                if(it==0 || it==2){
                    if(x>1)project(i-2,i,2*l,.081f);
                    if(y>1)project(i-2*W,i,2*l,.073f);
                }
            }
        }
        if(output){
            // A discrete hoist pin can concentrate the residual error in
            // the second link. Spread that displacement away from the clips.
            for(int it=0;it<8;it++){
                for(int y=0;y<H;y++)for(int x=1;x<W;x++){
                    int i=y*W+x;
                    if(y)project(i-W,i,l,.93f);
                    V d=p[i]-p[i-1];float len=d.length();
                    p[i]=p[i-1]+d*(clamp(len,.981f*l,1.019f*l)/len);
                }
            }
            fwrite(p.data(),sizeof(V),N,out);p.swap(sim);
        }
    }
    fclose(wind);fclose(out);
}
