# CMS DMEPOS Jurisdiction Lists

Complete CSV and tab-delimited products in the official DMEPOS jurisdiction-list ZIPs linked by the CMS Information Center, covering its listed editions from 2022 through October 2026. Source edition boundaries are retained; not a claim that every calendar quarter is available.

**6,124 product rows in 17 tables.** The source grain is a source record. Code groups/ranges remain text; legacy continuation records retain blank HCPCS cells and must be read with the preceding record. All nonblank records after the source header are retained without joining or expanding ranges. Jurisdiction assignment does not imply Medicare coverage or payment; CMS explicitly includes nonpayable codes. Deleted-code dates, shared MAC jurisdiction and comments must be read with the original notes. Updated-code bold styling is present only in companion workbooks where supplied, not represented by plain CSV. Source ZIPs retain those workbooks. Revisions and editions overlap and are not additive.

[Official CMS source](https://www.cms.gov/medicare/enrollment-renewal/providers-suppliers/information-centers/dmepos). Original ZIPs, immutable SHA256 manifests and full validation records accompany this release. Independent CSV parsing was compared with all database cells; every source CSV record is reconstructible from _source_rows. Companion workbooks/PDFs are retained but not automatically counted as distinct data. Source table boundaries remain explicit. Technical metadata/audit tables are excluded from catalog counts.

```python
import datapond
con = datapond.connect('cms-dmepos-jurisdiction')
try:
    con.execute("SET threads=1; SET memory_limit='128MiB'; SET max_temp_directory_size='0B'")
    print(con.execute('SELECT * FROM jurisdiction_17155694971d_1 LIMIT 5').fetchall())
finally:
    con.close()
```

```r
library(datapond)
con <- dp_connect('cms-dmepos-jurisdiction')
tryCatch({
  DBI::dbExecute(con, "SET threads=1")
  DBI::dbExecute(con, "SET memory_limit='128MiB'")
  DBI::dbExecute(con, "SET max_temp_directory_size='0B'")
  print(DBI::dbGetQuery(con, "SELECT * FROM jurisdiction_17155694971d_1 LIMIT 5"))
}, finally=dp_disconnect(con))
```

Public-client tests are recorded at publication. Queries return bounded samples; remote scans can still occur. Preserve CMS attribution and original third-party notices; no blanket CC0 claim. No patient-level restricted claims or employer data were used.

| Table | Official CSV member | Rows |
|---|---|---:|
| `jurisdiction_7dfabfac4523_1` | 508-compliant-version-October_2026_DMEPOS_Jurisdiction 101526.csv | 392 |
| `jurisdiction_17155694971d_1` | 508-compliant-version-July_2026_DMEPOS_Jurisdiction 080526.csv | 372 |
| `jurisdiction_afda4c3c41b3_1` | 508_Version_April_2026_DMEPOS_Jurisdiction_031826.csv | 352 |
| `jurisdiction_7f24b42e5e78_1` | 508 Version January 2026 DMEPOS Jurisdiction 121925.csv | 435 |
| `jurisdiction_2656ccf0ed82_1` | Section 508 version of January 2025 DMEPOS Jurisdiction List Revised.csv | 364 |
| `jurisdiction_cf79e6565e1a_2` | 508-compliant-version-of-Updated_October_2025_DMEPOS_Jurisdiction_10_21_25_.csv | 388 |
| `jurisdiction_12fd64c84f21_1` | 508_Version_July_2025_DMEPOS_Jurisdiction_List_Rev_062425__1.csv | 382 |
| `jurisdiction_75c825c2a5c3_1` | 508_Version_April_2025_DMEPOS_Jurisdiction_List_1_.csv | 376 |
| `jurisdiction_9bc40a7cb04e_1` | January_2024_DMEPOS_Jurisdiction_List_010924.txt | 334 |
| `jurisdiction_888a5c47f1d0_1` | Section 508 version of October 2024 DMEPOS Jurisdiction List 093024.csv | 348 |
| `jurisdiction_0ff1de8457c3_2` | July 2024-DMEPOS-Jurisdiction-List/508_Version_July_2024_DMEPOS_Jurisdiction_List_061124.csv | 345 |
| `jurisdiction_f1a8dd0065fe_1` | 508_Compliant_Version_of_JURIS94B.csv | 339 |
| `jurisdiction_0cb424af7323_1` | 508-compliant-version-of-DMEPOS_Jurisdiction_List_for_January_2023_Revised.txt | 338 |
| `jurisdiction_cb4c2c29cd90_1` | 508-compliant-version-April_2023_DMEPOS_Jurisdiction_List_revisions_032123.csv | 351 |
| `jurisdiction_d13693a7d256_2` | Section-508-Version-DMEPOS_Jurisdiction_List_Revised_Jan_2022__4___1_.csv | 334 |
| `jurisdiction_9fb8a0f756ce_1` | 508-Version-JURIS94B.csv | 339 |
| `jurisdiction_5195119631ac_1` | 508_Compliant_Version_of_JURIS94B.csv | 335 |

The build uses one thread, bounded memory/spill and a 5 GiB reserve in the cloud workspace. Original source archives are retained. Reproduction uses the included builders and frozen inventories in the documented original workspace layout; no builder publishes. BACKLOG.json records remaining scope.

Immutable release: https://huggingface.co/datasets/Nason/cms-dmepos-jurisdiction-database/tree/a70bd21d6822b4686f0c5aab27c0971a22891f52 (previous release: https://huggingface.co/datasets/Nason/cms-dmepos-jurisdiction-database/tree/08614eda0cf9b4a3393bd14162fe343973f7c3bf)


### Standalone source checkout

Install requirements.txt and run the family-specific build_*.py script from this checkout. Frozen source inventories resolve beside the script. build.py supplies shared helpers; its utilization plan is required only when running utilization builds. Program archives are built by build_program.py followed by build_program_archive.py. Builders refresh from the inventoried official URLs; for exact past releases use the retained immutable source archives and verify source-lock hashes. The published database and original source archives are unchanged by this source-layout repair.
