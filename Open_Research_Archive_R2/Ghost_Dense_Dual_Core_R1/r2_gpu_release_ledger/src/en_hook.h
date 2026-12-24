#ifndef EN_HOOK_H
#define EN_HOOK_H
#include "scale.h"
void en_begin(SNet*);
void en_before_native_release(SNet*);
void en_after_native_release(SNet*,const float(*)[BN_D]);
void en_after_diffusion(SNet*);
void en_after_decay(SNet*);
#endif
