/* ---- dew KMI CRC override (KMI contract) ----
 * GKI kernels export symbols with CRCs PINNED to the KMI contract
 * (android/abi_gki_aarch64.stg + the vendor modules' own recorded CRCs),
 * not freshly computed. Vendor modules built against the KMI record those
 * pinned CRCs. A custom kernel that adds code which does NOT change any
 * exported type (BakaSU + SUSFS) must therefore emit the pinned CRCs.
 * Table file (env GENKSYMS_KMI_CRC_FILE): one "0xCRC symbol" per line.
 * Load = hash-insert, lookup = same hash + linear probe.
 * ---------------------------------------------------------------------- */
#define KMI_MAX 16384
static char *kmi_names[KMI_MAX];
static unsigned long kmi_vals[KMI_MAX];
static int kmi_state = -1;   /* -1 = not loaded, -2 = empty, >=0 = count */

static unsigned int kmi_hash(const char *name)
{
	unsigned int h = 0;
	const char *q;
	for (q = name; *q; q++)
		h = (h * 31 + (unsigned char)*q) % KMI_MAX;
	return h;
}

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
					unsigned int h;
					char *nm;
					if (!sp)
						continue;
					*sp = 0;
					nm = sp + 1;
					nm[strcspn(nm, "\r\n")] = 0;
					h = kmi_hash(nm);
					while (kmi_names[h])
						h = (h + 1) % KMI_MAX;
					kmi_vals[h] = strtoul(line, NULL, 16);
					kmi_names[h] = strdup(nm);
					if (!kmi_names[h])
						break;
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
		unsigned int h = kmi_hash(name);
		while (kmi_names[h]) {
			if (!strcmp(kmi_names[h], name))
				return kmi_vals[h];
			h = (h + 1) % KMI_MAX;
		}
	}
	return 0;
}
