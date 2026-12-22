#include "semantic_readout.hpp"
#include <cassert>
#include <sstream>
#include <limits>
#include <iostream>
int main(){
  std::vector<float> state={-.5f,.5f,.5f,.5f,-.5f,-.5f};
  auto before=state;auto r=semantic_readout::group_means(state,2);
  assert(state==before&&r.size()==3&&r[0]==0&&r[1]==.5&&r[2]==-.5);
  std::ostringstream s;semantic_readout::json_array(s,r);assert(s.str()=="[0,0.5,-0.5]");
  state[0]=std::numeric_limits<float>::quiet_NaN();bool failed=false;
  try{semantic_readout::group_means(state,2);}catch(const std::runtime_error&){failed=true;}
  assert(failed);std::cout<<"PASS: signed group means, read-only state, JSON encoding, nonfinite rejection\n";
}
