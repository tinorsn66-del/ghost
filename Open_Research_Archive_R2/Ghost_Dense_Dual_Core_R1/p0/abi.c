#include <stdio.h>
#include "en_model.h"
#define P(x) printf("%s,%zu\n",#x,sizeof(x))
int main(void){P(BNCell);P(SSynapse);P(PSynapse);P(SNet);P(ENFast);P(ENPeptide);P(ENEndocrine);P(ENLedger);P(ENState);return 0;}
