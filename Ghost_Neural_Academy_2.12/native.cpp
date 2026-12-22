#include <cmath>
#include <vector>
extern "C" void ghost_recall(const float* w,const int* idx,const float* initial,float* result,int n,int k,int threads){
 std::vector<float> a(initial,initial+n),b(n);
 #pragma omp parallel num_threads(threads)
 {
  for(int t=0;t<20;++t){
   #pragma omp for schedule(static)
   for(int i=0;i<n;++i){float s=0;for(int j=0;j<k;++j)s+=w[i*k+j]*a[idx[i*k+j]];b[i]=std::tanh(.15f*a[i]+s);}
   #pragma omp single
   a.swap(b);
  }
 }
 for(int i=0;i<n;++i)result[i]=a[i];
}
extern "C" void ghost_update(float* w,const int* idx,const float* pat,int n,int k,int threads){
 #pragma omp parallel for num_threads(threads) schedule(static)
 for(int i=0;i<n;++i){float s=0;for(int j=0;j<k;++j)s+=w[i*k+j]*(.8f*pat[idx[i*k+j]]);float e=std::atanh(.8f)*pat[i]-s;for(int j=0;j<k;++j)w[i*k+j]+=(.2f/(k*.64f))*e*(.8f*pat[idx[i*k+j]]);}
}
