/* Exact CM2 count evolution on precomputed context IDs.  Context construction
 * and verification live in sweep.py.  Counts stay integral; only coding cost
 * uses floating point.  Repeated IDs are deliberately updated repeatedly. */
#include <stdint.h>
#include <stdlib.h>
#include <math.h>

void score(const uint32_t *ids, const uint8_t *ys, long nb, int no,
           long nc, long primer_bits, int inc, int div, int add, int boost,
           int shiftmode, int cap, int mode, const int *priors, int np,
           double *out, uint64_t *trip) {
    uint32_t *c = calloc(2 * nc, sizeof(uint32_t));
    for (int p=0;p<np;p++) out[p]=0;
    for (long i=0;i<nb;i++) {
        uint64_t v[2]={0,0};
        for (int w=0;w<no;w++) {
            uint32_t *a=c+2*ids[i*no+w];
            int shift=w;
            if(shiftmode==1) shift=w-w/4;
            if(shiftmode==2) shift=w+w/4;
            if(shiftmode==3) shift=w*3/4;
            if(shiftmode==4) shift=0;
            for(int y=0;y<2;y++) v[y]+=(uint64_t)a[y]<<(shift+boost*(a[1-y]==0));
        }
        int y=ys[i];
        if (i>=primer_bits) {
            for(int p=0;p<np;p++) out[p]-=log2((double)(v[y]+priors[p])/(double)(v[0]+v[1]+2*priors[p]));
            if(trip) { trip[2*(i-primer_bits)]=v[0]+priors[0];trip[2*(i-primer_bits)+1]=v[1]+priors[0]; }
        }
        for(int w=0;w<no;w++) {
            uint32_t *a=c+2*ids[i*no+w];
            uint32_t old=a[1-y], next=old/div+add;
            if(mode==1) next=old* (div-1)/div; /* proportional decay */
            if(mode==2) next=old>add?old-add:0; /* subtractive decay */
            if(mode==3) next=(old+add)/div; /* add before division */
            a[y]+=inc;
            if(cap && a[y]>(uint32_t)cap) a[y]=cap;
            a[1-y]=old<next?old:next;
        }
    }
    free(c);
}
