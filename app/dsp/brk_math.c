/* SPDX-License-Identifier: MPL-2.0 */
/* CHOPPAH: one copy of the maths for the block-rate code of every unit (settings mapped, envelopes' rates, filters'
 * coefficients): brk_math.h's inline versions stay for the per-sample code. */
#include "brk_math.h"

#if defined(__PI32V2__)
int brk_cram_ok;                         /* (LOAF KUBYZ: set by the app once plat_cache_ram passed its test) */
#else
int brk_cram_ok = 1;                     /* (the computer: BRK_CRAM is plain RAM) */
#endif

BRK_COLD float brk_exp2f_c(float x) { return brk_exp2f(x); }
BRK_COLD float brk_log2f_c(float x) { return brk_log2f(x); }
BRK_COLD float brk_tan_pi_c(float f_over_sr) { return brk_tan_pi(f_over_sr); }
