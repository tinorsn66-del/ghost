from pathlib import Path
import re
p=Path('src/glsl_common.inc').read_text().replace('#extension GL_GOOGLE_include_directive : require','#extension GL_GOOGLE_include_directive : require\n#extension GL_EXT_shader_explicit_arithmetic_types_int64 : require\n#extension GL_ARB_gpu_shader_fp64 : require')
soft=Path('src/softdiv.inc').read_text().replace('if(ea==255u||eb==255u)return U(FROM(ua)/FROM(ub));','if(ea==255u||eb==255u){invalid_flag=true;return 0u;}').replace('if(eb==0u){if(ea==0u)return 0xffc00000u;return sa|0x7f800000u;}','if(eb==0u){invalid_flag=true;return 0u;}')
# Source constants as exact uint32 bit patterns (not reparse hex float in GLSL).
import struct
s=Path('src/optimized.c').read_text()
def bits(x):return struct.unpack('<I',struct.pack('<f',x))[0]
def const(name):
 x=re.search(r'\b'+name+r'\[BN_C\]\s*=\s*\{([^}]+)\}',s).group(1).split(',')
 return ','.join(f'0x{bits(float.fromhex(v.strip().rstrip("f")) if "0x" in v else float(v.strip().rstrip("f"))):08x}u' for v in x)
pre='''
#define GLU 0
#define GABA 1
#define ACH 2
#define GLY 3
#define ADO 4
#define DA 5
#define HT5 6
#define END 7
#define AEA 8
#define ENK 9
#define OXT 10
#define AVP 11
#define PRL 12
#define SP 13
#define DYN 14
#define NE 15
#define EPI 16
#define CORT 17
#define ORX 18
#define MEL 19
#define EN_PEPTIDE_N 7
#define EN_FAST_COUNT 5
#define EN_PEPTIDE_AVP 11
#define EN_PRL 12
#define EN_CORT 17
#define EN_MEL 19
#define BIT(k) (1u<<(k))
const uint en_fast_channels[5]=uint[5](3,4,6,8,16);
const uint en_peptide_channels[7]=uint[7](7,9,10,11,13,14,18);
const uint end_ch[3]=uint[3](12,17,19);
struct ENFast{float reserve[5];float precursor[5];float production[5];float replenish[5];float loss[5];float pending[5];float slow;float previous_ca;uint phenotype;};
struct ENPeptide{uint phenotype;float reserve[7];float production[7];float pending[7];float fast_activity;float slow_activity;float slow_calcium;float dendritic_prime;};
struct ENEndocrine{float demand_fast;float demand_slow;float prl_drive;float cort_drive;float mel_drive;float phase;float ambient_activity;float reserve[3];float precursor[3];float last_production[3];float last_replenishment[3];float pending[3];float recent_activity;float cort_feedback;};
bool invalid_flag=false;
'''
constants='const uint baseline_bits[20]=uint[20]('+const('bn_baseline')+');\nconst uint decay_bits[20]=uint[20]('+const('decay_factor')+');\n'
Path('src/en.comp').write_text(p+pre+soft+'\n'+Path('src/en_modules.inc').read_text()+constants+Path('src/en_ledger_body.inc').read_text())
