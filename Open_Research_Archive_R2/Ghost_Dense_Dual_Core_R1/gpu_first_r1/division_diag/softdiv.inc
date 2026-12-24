/* Integer restoring division for finite binary32 operands under CPU FTZ/DAZ.
   mantissa normalized A/B in [1,2), remainder <B, 2*remainder <2^25,
   hence 32-bit exact; 23 quotient fraction digits plus remainder for RNE.
   e=-127 requires rounding on the subnormal grid then FTZ unless reaches min normal.
   NaN/Inf input fallback unverified; no such operands in finite diagnostic. */
uint softdivbits(uint ua,uint ub){
 uint sa=(ua^ub)&0x80000000u;
 uint ea=(ua>>23)&255u,eb=(ub>>23)&255u;
 if(ea==255u||eb==255u)return U(FROM(ua)/FROM(ub));
 if(eb==0u){if(ea==0u)return 0xffc00000u;return sa|0x7f800000u;}
 if(ea==0u)return sa;
 uint a=(ua&0x7fffffu)|0x800000u,b=(ub&0x7fffffu)|0x800000u;
 int ex=int(ea)-int(eb);
 if(a<b){a<<=1;ex--;}
 if(ex>127)return sa|0x7f800000u;
 if(ex<-127)return sa;
 int n=ex==-127?22:23;
 uint q=1u,rem=a-b;
 for(int k=0;k<n;k++){rem<<=1;q<<=1;if(rem>=b){rem-=b;q|=1u;}}
 uint twice=rem<<1;
 if(twice>b||(twice==b&&(q&1u)!=0u))q++;
 if(ex==-127)return sa|(q==0x800000u?0x00800000u:0u);
 if(q==0x1000000u){q>>=1;ex++;if(ex>127)return sa|0x7f800000u;}
 return sa|(uint(ex+127)<<23)|(q&0x7fffffu);
}
float softdivide(float a,float b){return FROM(softdivbits(U(a),U(b)));}
