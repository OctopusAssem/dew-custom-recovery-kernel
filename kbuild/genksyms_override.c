/* ---- dew KMI CRC override (KMI contract) ----
 * GKI kernels export symbols with CRCs PINNED to the KMI contract
 * (android/abi_gki_aarch64.stg), not freshly computed. Vendor modules
 * built against the KMI record those pinned CRCs. A custom kernel that
 * adds code which does NOT change any exported type (BakaSU + SUSFS)
 * must therefore emit the pinned CRCs. Table file (env
 * GENKSYMS_KMI_CRC_FILE): one "0xCRC symbol" per line.
 * ---------------------------------------------------------------------- */
#define KMI_MAX 16384
static char *kmi_names[KMI_MAX];
static unsigned long kmi_vals[KMI_MAX];
static int kmi_state = -1;   /* -1 = not loaded, -2 = empty, >=0 = count */

static unsigned long kmi_crc_override(const char *name)
{
	if (kmi_state == -1) {
		const char *p = getenv("GENKSYMS_KMI_CRC_FILE");
		kmi_state = -2;
		if (p && *p) {
			FILE *f = fopen(p, "r");
			if (f) {
				char line[512];
				int n = 0;
				while (n < KMI_MAX &&
				       fgets(line, sizeof(line), f)) {
					char *sp = strchr(line, ' ');
					if (!sp)
						continue;
					*sp = 0;
					kmi_vals[n] = strtoul(line, NULL, 16);
					kmi_names[n] = strdup(sp + 1);
					if (!kmi_names[n])
						break;
					kmi_names[n][strcspn(kmi_names[n],
							    "\r\n")] = 0;
					n++;
				}
				fclose(f);
				kmi_state = n;
			}
		}
		if (kmi_state == -2)
			return 0;
	}
	if (kmi_state < 0)
		return 0;
	{
		unsigned int h = 0;
		const char *q;
		for (q = name; *q; q++)
			h = (h * 31 + (unsigned char)*q) % KMI_MAX;
		while (kmi_names[h]) {
			if (!strcmp(kmi_names[h], name))
				return kmi_vals[h];
			h = (h + 1) % KMI_MAX;
		}
	}
	return 0;
}
