[<kbd> View page source on GitHub </kbd>](https://github.com/scverse/gget/blob/main/docs/src/en/updates.md)

## ✨ What's new

#### *gget* officially became part of [*scverse*](https://scverse.org/) on June 9, 2026. 🥳🥳🥳

**Version ≥ 0.30.9** (Dec 13, 2026):

- [`gget search`](search.md): `mysql-connector-python` (GPL-licensed) is now an optional dependency. **Install it with `gget setup search` or `pip install 'gget[search]'` before using `gget search`**; gget raises a clear error with these instructions if it is missing.
- [`gget seq`](seq.md): Nucleotide sequences of transcripts are now the spliced transcript sequence (cDNA) instead of the genomic sequence spanned by the transcript (exons and introns). This also applies to the transcripts returned with `isoforms=True`. Gene IDs still return the genomic sequence. Resolves [issue 187](https://github.com/scverse/gget/issues/187).
- [`gget info`](info.md):
  - NCBI gene IDs, synonyms and descriptions are fetched from NCBI E-utilities instead of by scraping the NCBI Gene website, which no longer returned these fields.
  - Exon and translation IDs are looked up without Ensembl's `expand` option, which Ensembl now rejects for these IDs.
- Ensembl REST API requests (`gget info`, `gget seq` and others) now use `https`, since Ensembl rejects plain `http` requests. Resolves [issue 287](https://github.com/scverse/gget/issues/287).
- Ensembl and other REST queries now retry on transient upstream errors (HTTP 429/5xx, dropped connections).
- [`gget setup`](setup.md):
  - When `uv` is available, packages are installed into the Python interpreter running gget.
  - `gget setup alphafold` now installs AlphaFold v2.3.2 (instead of AlphaFold's `main` branch, which no longer installs the `alphafold` package) and adds the missing `biopython` dependency. Resolves [issue 264](https://github.com/scverse/gget/issues/264).
- [`gget alphafold`](alphafold.md) documentation: Added an optional "Read online" link next to the AlphaFold Nature DOI in the References.
- [`gget search`](search.md): Bound search terms in the gene and transcript SQL queries, preserving partial-match behaviour while preventing terms such as apostrophes from breaking the query.
- Fixed FASTA parsing when the final header has no sequence: a `ValueError` is now raised instead of returning the previous record's sequence or an invalid sequence value. Blank lines after a header no longer hide a missing sequence.
- [`gget virus`](virus.md):
  - Cached downloads (SARS-CoV-2 and Alphainfluenza) keep their metadata again. The internal metadata file was written as one line, so every record was dropped and queries returned no sequences.
  - The metadata CSV fills Organism Name, Submitters, Organization, Submitter Country, Isolate, Sample Name, Collection Date and Virus Lineage again, from data gget already downloads.
  - Filters documented as accepting a list (for example `submitter_country`, `gen_mol_type`, `lineage`, `genotype`, `has_proteins`) now accept a list or comma-separated values, and keep a sequence if any value matches.
- [`gget cellxgene`](cellxgene.md): `-mo / --meta_only` on the command line now returns only the metadata, as documented. It previously did the opposite.
- [`gget mutate`](mutate.md): `-k` now defaults to 30 on the command line, as in Python. Running without `-k` previously crashed.
- [`gget info`](info.md): `pdb=True` now works with three or more Ensembl IDs, and the `all_translations`, `translation_starts` and `translation_ends` columns now hold translation data instead of exon data.
- [`gget opentargets`](opentargets.md): The `diseases` and `interactions` resources now return all results up to `limit` instead of only the first page.
- [`gget diamond`](diamond.md) and [`gget elm`](elm.md): DIAMOND's version line no longer appears in standard output, so JSON output can be piped or saved directly.
- [`gget cosmic`](cosmic.md): `-o / --out` in query mode now accepts a file path, as documented. A folder still works.
- [`gget opentargets`](opentargets.md): Verified compatibility with Open Targets Platform release 26.09 (September 2026). All `gget opentargets` GraphQL queries work unchanged against API 26.9.0 and the returned columns are unchanged; the unit-test fixtures were refreshed for the new data release.
- Docs: removed the Google Analytics tag and replaced embedded YouTube videos with thumbnail links. The [`gget alphafold`](alphafold.md) demo video is back as a thumbnail link.
- Developer tooling: switched from pre-commit.ci to autofix.ci, switched markdown formatting to panache, and added a 20-minute timeout to the BLAST tests. Unit tests were updated for upstream data changes (COSMIC v105, DIAMOND float tolerance, cBioPortal, Ensembl), the live BLAST nt test is skipped unless `GGET_TEST_LIVE_BLAST` is set, and ELM tests skip when the ELM database is unavailable.

**Version ≥ 0.30.8** (Jun 28, 2026):

- [`gget g2p`](g2p.md): Either `gene` or `--uniprot_id` is now sufficient — whichever is missing is resolved via UniProt and cached. Gene→UniProt picks the canonical reviewed human Swiss-Prot entry; the resolution and its limitations are logged. The canonical pair is **always** prepended to the result as `gene_name` / `uniprot_id` columns (and stored on `df.attrs`), so the output schema is invariant regardless of input mode. Existing call sites continue to work.
  - New `residues=` filter (Python: int / list / range / set; CLI `--residues 100,200,300` or `100-200`) restricts `features` / `alignment` to specific positions client-side.
  - `map` results gain a parsed `PDB Ids List` column (`list[str]`) alongside the comma-joined `PDB Ids` string, for direct chaining into [`gget pdb`](pdb.md).
  - Fixed silent failure when the gene/UniProt pair was unknown: G2P returns HTTP 200 with a JSON `{"status":"failure",...}` body that was being parsed as a single TSV column. Now logged as an error and returns `None`.
  - All failure modes now return `None` (was a mix of `None` and empty `DataFrame`).
  - Added retries with exponential backoff on transient failures (5xx, connection errors, timeouts).
  - URL-encoded path segments.
  - New `out=` Python argument writes the result to an explicit CSV path (takes precedence over `save`).
- [`gget alphafold`](alphafold.md): Added a new `jackhmmer_savedir` argument (`-jhd`/`--jackhmmer_savedir` on the command line) that lets you choose where the temporary jackhmmer files are stored. By default, `gget alphafold` still creates a `~/tmp/jackhmmer/` folder in your home directory (which can take up to ~2 GB of disk space); the new argument lets you redirect these files elsewhere, e.g. to a disk with more free space. Resolves [issue 49](https://github.com/scverse/gget/issues/49).
- [`gget pdb`](pdb.md): Added support for the PDBx/mmCIF structure format (fixes [issue 178](https://github.com/scverse/gget/issues/178) and [issue 177](https://github.com/scverse/gget/issues/177)).
  - New `resource="mmcif"` option downloads the structure in PDBx/mmCIF format (`.cif`).
  - The default `resource="pdb"` now automatically falls back to PDBx/mmCIF when the legacy PDB file is unavailable (e.g. for large structures), since the legacy PDB format is being phased out by RCSB. A warning is logged and saved files use the correct extension (`.cif`).
- [`gget opentargets`](opentargets.md): Adapted to several upstream Open Targets GraphQL API changes:
  - **Fixed**: `gget opentargets resource="drugs"` was failing with `HTTP 400 — Field 'synonyms' of type '[DrugLabelAndSource!]!' must have a sub selection.` Open Targets changed `Drug.synonyms` and `Drug.tradeNames` from scalar lists to lists of structured `DrugLabelAndSource` objects. The internal GraphQL query was updated to request the `label` sub-field; the `drug.synonyms` / `drug.tradeNames` columns in the returned DataFrame remain `list[str]`, so existing user code is unaffected.
  - **Fixed**: `gget opentargets resource="expression"` had started returning an empty DataFrame because Open Targets retired the `Target.expressions` field. The query now uses the current `Target.baselineExpression` field. **The returned columns have changed** because the upstream data model changed: results are now per-biosample (tissue/cell type) baseline expression summary statistics (`median`, `min`, `q1`, `q3`, `max`, `unit`) with `tissueBiosample`/`celltypeBiosample` identifiers and `datasourceId`/`datatypeId`, instead of the old per-tissue RNA `zscore`/`value`/`level` fields. A gene can have thousands of biosamples; the page size follows `--limit` (capped at the API's 3000-per-request maximum), and a warning is logged if results are truncated — narrow with `--filters` (e.g. `datasourceId`, `datatypeId`). Resolves [issue 247](https://github.com/scverse/gget/issues/247).
  - **Docs**: Clarified the meaning of the `diseases` resource `score` column (OpenTargets' single overall target–disease association score, 0–1, aggregated across all data types/sources — not a per-data-source score) and that `disease.id` values are EFO-mapped traits that include not only MONDO diseases but also phenotypes (`HP_*`) and measurements (`EFO_*`), with an example of how to filter to MONDO disease terms only. Addresses [issue 168](https://github.com/scverse/gget/issues/168).
- [`gget archs4`](archs4.md) (tissue mode): No longer crashes with `KeyError: ['color'] not found in axis` when ARCHS4 intermittently omits the optional `color` column from its CSV response. The column is now dropped only if present. Output also has a deterministic row order (sorted by `median` descending, with `id` as tiebreaker) so equal-median tissues no longer flip order between requests.
- [`gget bgee`](bgee.md): Outbound Bgee API requests now send a `User-Agent: gget/<version>` header so the Bgee service can attribute (and, if needed, allow-list) gget traffic, improving resilience against intermittent request blocking.

**Version ≥ 0.30.7** (Jun 21, 2026):

- [`gget cellxgene`](cellxgene.md): Added support for the three non-human primate species available in the CZ CELLxGENE Census LTS `2025-11-08`: rhesus macaque (`macaca_mulatta`), common marmoset (`callithrix_jacchus`), and chimpanzee (`pan_troglodytes`).
  - The `species` argument (both Python and command line) now accepts all five supported organisms; the CLI `choices`, help text, and docstrings list them.
  - Added early validation of the `species` argument that raises a clear `ValueError` listing the supported species, instead of failing later inside the Census API call.
  - Note: the new primate species require `census_version="2025-11-08"` (LTS) or newer.
- Docs/README: updated `gget` repository and manual URLs from `pachterlab` to `scverse` (`github.com/scverse/gget`, `scverse.org/gget`) to reflect the project's move under the scverse organization. Links to separate resources (`pachterlab/gget_examples`, `pachterlab/kvar`, `pachterlab/varseek`, and the Pachter Lab homepage) were left unchanged. Resolves [issue 217](https://github.com/scverse/gget/issues/217).
- [`gget g2p`](g2p.md): **New module** to query the [Genomics 2 Proteins (G2P) portal](https://g2p.broadinstitute.org/) for residue-level protein structure/function annotations — per-residue features (AlphaFold pLDDT, UniProt sites, predicted pockets, PTMs), the gene–transcript–protein–isoform–structure map, and isoform alignments. Resolves [issue 138](https://github.com/scverse/gget/issues/138).
- Deprecations:
  - [`gget alphafold`](alphafold.md) and [`gget gpt`](gpt.md) are no longer actively maintained. Both now emit a warning when invoked, and a deprecation notice was added to the top of each module's docs.
- Bug fixes:
  - [`gget search`](search.md): Missing values are now consistently returned as `None` instead of `NaN`, both in scalar cells and inside synonym lists (`[None]` rather than `[nan]` for genes with no synonyms). The previous output was an artifact of `SQL LEFT JOIN`s surfacing as pandas `NaN`s; the JSON output was already `null` either way, so this only affects the DataFrame return path.
  - [`gget mutate`](mutate.md): Fixed `pyarrow.lib.ArrowNotImplementedError: Function 'binary_join_element_wise' has no kernel matching input types (large_string, null, large_string)` when the input contained no substitutions (only deletions/insertions/delins/duplications/inversions). The substitution-only sequence-build branches now short-circuit on an empty selection instead of triggering an arrow-string kernel that older `pyarrow` versions don't implement.
  - [`gget muscle`](muscle.md) and [`gget diamond`](diamond.md): When the bundled MUSCLE / DIAMOND binary fails because a system library is missing (most commonly `libgomp` / `libomp` on macOS without Homebrew gcc/libomp installed), gget now raises a clear `RuntimeError` naming the missing library and the exact `brew install` / `apt install` command to fix it — instead of the raw `dyld` / `ld.so` error spilling onto stderr.
  - [`gget muscle`](muscle.md): When the MUSCLE binary fails, gget now exits with a non-zero status code instead of silently exiting 0. Pipelines and CI scripts can finally detect MUSCLE failures programmatically.
- Developer tooling / packaging:
  - Migrated packaging to a single `pyproject.toml` (the [hatchling](https://hatch.pypa.io/) build backend); removed `setup.py`, `setup.cfg`, `requirements.txt`, `dev-requirements.txt`, and `MANIFEST.in`. Runtime dependencies and the `test` dependency group are now declared in `pyproject.toml`.
  - The minimum supported Python version is now **3.12**; CI tests on 3.12, 3.13, and 3.14.
  - `cellxgene-census` is now declared as an optional extra (`pip install gget[cellxgene]`) because it has no wheels for Python 3.14 yet. Users who install it via `gget setup cellxgene` are unaffected.
  - Added a [pre-commit](https://pre-commit.com/) configuration (lint + format via [ruff](https://docs.astral.sh/ruff/), plus standard hygiene hooks). Run `prek run --all-files` (or `pre-commit run --all-files`) before opening a PR.
  - Added type annotations across the entire `gget/` source tree (175 functions across all 28 source files) and wired [mypy](https://www.mypy-lang.org/) into the pre-commit config with a permissive baseline. IDE intellisense and downstream typed-code consumers benefit immediately; the type-error baseline can be tightened module-by-module over time.
  - Modernized the test CI to use [uv](https://docs.astral.sh/uv/) and run on pull requests, and added package-build-check and PyPI trusted-publishing workflows.

**Version ≥ 0.30.6** (Jun 10, 2026):

- [`gget blat`](blat.md): Improved resilience against UCSC BLAT endpoint failures (fixes intermittently failing tests).
  - Added retry-with-exponential-backoff for transient failures (HTTP 429/5xx, network errors, and non-JSON 200 responses caused by UCSC rate-limiting or HTML error pages). Up to 4 attempts with 1.5s → 3s → 6s backoff.
  - Replaced the misleading "sequence too short or assembly invalid" message with the actual server response (status code, response preview) so failures are diagnosable.
  - `HTTPError` and `URLError` are now caught explicitly instead of bubbling up as unhandled exceptions.
- Bug fixes:
  - [`gget cosmic`](cosmic.md): Fixed misleading error message when the download step fails — was reporting the previous command's return code/stderr instead of the failing command's.
  - [`gget cosmic`](cosmic.md): Narrowed the JSON parse exception handler to `json.JSONDecodeError` so unrelated `ValueError`s are no longer masked by the "Failed to download file" message.
  - `gget --version`, `gget --help`, `gget` invoked with no arguments, and `gget <module>` with no further arguments now all exit with status 0 instead of 1, so CI scripts and shell pipelines no longer treat these informational outputs as failures.
  - Added request timeouts to previously-unguarded `requests` calls in [`gget ref`](ref.md), [`gget info`](info.md), [`gget 8cube`](8cube.md), [`gget enrichr`](enrichr.md), and [`gget opentargets`](opentargets.md). Default is 10s connect / 60s read; configurable via the new `DEFAULT_REQUESTS_TIMEOUT` constant.
  - Narrowed a bare `except:` in `utils.get_uniprot_seqs` to `(KeyError, IndexError, TypeError)` so unrelated errors (including `KeyboardInterrupt`) are no longer swallowed.
  - Added `utils.http_json()` and `utils.dig()` helpers that issue a request and parse JSON / walk a nested response path with consistent error reporting. Migrated [`gget bgee`](bgee.md), [`gget opentargets`](opentargets.md), and one `.json()` callsite in [`gget virus`](virus.md) to use them; remaining modules will migrate opportunistically. Upstream HTML error pages, malformed JSON, and missing response keys now surface as clear `RuntimeError`s naming the failing service instead of cryptic `JSONDecodeError` / `KeyError` tracebacks.
  - `utils.http_json()` now retries transient failures (connection errors, read timeouts, HTTP 5xx) up to 3 times with exponential backoff. Smooths over short upstream blips (e.g. bgee.org read timeouts) without affecting 4xx errors, which still raise immediately.
  - [`gget virus`](virus.md): Replaced 11 bare `except: pass` blocks around `file.close()` / `os.remove()` cleanup calls with narrowed `except OSError` handlers that log the failure at `DEBUG`. Previously, real I/O issues during cleanup (disk full, permissions) were silently dropped and the cleanup path also swallowed `KeyboardInterrupt`.
  - [`gget cbio`](cbio.md): Fixed a code path in `cbio_plot` that called the removed-in-pandas-2.0 `DataFrame.append()` inside a loop when filling missing CNA genes — the entire branch crashed on modern pandas. It now builds a single DataFrame of missing rows and concatenates once.
- Performance:
  - `utils.get_uniprot_seqs`: Collect per-ID DataFrames in a list and `pd.concat(..., ignore_index=True)` once at the end, avoiding the O(n²) cost of growing a DataFrame inside the request loop.
  - Cached `utils.find_latest_ens_rel`, `utils.search_species_options`, `utils.ref_species_options`, and `utils.find_nv_kingdom` with `functools.lru_cache`. These hit Ensembl FTP listings that are stable for a release; repeated calls within one Python process are now free.
  - Added `utils.parallel_map`, a thin `ThreadPoolExecutor` wrapper for I/O-bound work. Used to fan out `utils.get_uniprot_seqs` across the input ID list — looking up N IDs is now bounded by ~`N / pool_size` UniProt round-trips instead of `N`. Pool size defaults to 8 and can be overridden via the `GGET_MAX_WORKERS` environment variable.

**Version ≥ 0.30.5** (May 23, 2026):

- [`gget opentargets`](opentargets.md): Rewrote this module to reflect the new Open Targets API structure
  - some output column/key names may differ to reflect the new API structure
  - Removed the `--filter_mode` argument
- [`gget blast`](blast.md): Fixed compatibility with newer pandas versions (≥ 2.0) where `pd.read_html()` no longer accepts raw HTML strings directly, causing a `FileNotFoundError` / `OSError: Filename too long` error when parsing BLAST results
- [`gget cosmic`](cosmic.md): Added overwrite and gzip arguments to internals.

**Version ≥ 0.30.3** (Feb 26, 2026):

- [`gget virus`](virus.md): New filtering options, quiet mode, and improved download reliability
  - Added `--segment` filter for segmented viruses (e.g., Influenza A segments like 'HA', 'NA', 'PB1')
  - Added `--vaccine_strain` filter to include or exclude vaccine strain sequences
  - Added `--source_database` filter to select sequences from 'genbank' or 'refseq' (replaces `refseqOnly`)
  - Added `-q` / `--quiet` flag to suppress progress information
  - Extended fallback strategies for improved download reliability on large datasets
  - Command summary file now includes software version

**Version ≥ 0.30.2** (Feb 08, 2026):

- [`gget virus`](virus.md): Metadata streaming optimization, improved protein filtering, and enhanced error handling and retry logic
  - Metadata now streams to disk during fetch to prevent memory exhaustion on large datasets (100,000+ records)
  - Fixed metadata CSV mapping (camelCase → snake_case) for organism name, host, and collection date
  - Enhanced protein filtering for segmented viruses with improved FASTA header parsing
  - Added `annotated=False` option for filtering unannotated sequences
  - Added progress bars to batched sequence downloads
  - Fixed collection date naming bug
  - Improved error messages for invalid filter dates
  - Added enhanced retry attempts for virus name resolution
  - Added verbosity to influenza A and COVID-19 checking steps

**Version ≥ 0.30.0** (Jan 19, 2026):

- NEW MODULES:
  - [`gget 8cube`](8cube.md)
  - [`gget virus`](virus.md)
- SECURITY IMPROVEMENTS:
  - Replaced `os.system()` with f-strings containing URLs from external APIs in `gget/main.py`
  - Replaced `exec()` with `importlib.import_module()` in [`gget setup`](setup.md) for safer dynamic imports
  - Replaced `shell=True` subprocess calls with list-based arguments in [`gget muscle`](muscle.md), [`gget diamond`](diamond.md), and [`gget setup`](setup.md) to prevent command injection

**Version ≥ 0.29.3** (Sep 11, 2025):

- [`gget blat`](blat.md): Updated API request to new permissions.
- [`gget pdb`](pdb.md): Added wwpdb mirror; falls back to rcsb if wwpdb fails.
- [`gget cellxgene`](cellxgene.md): Improved argument handling; frontend unchanged. Fixes [issue 181](https://github.com/scverse/gget/issues/181).
- [`gget setup`](setup.md)/[`gget alphafold`](alphafold.md): Fixed pip_cmd bug in gget.setup("alphafold")

**Version ≥ 0.29.2** (Jul 03, 2025):

- gget can now be installed using `uv pip install gget`
  - All package metadata (version, author, description, etc.) is now managed in setup.cfg for full compatibility with modern tools like uv, pip, and PyPI
  - gget now uses a minimal setup.py and is fully PEP 517/518 compatible
- [`gget setup`](setup.md) will now try to use `uv pip install` first for speed and modern dependency resolution, and fall back onto `pip install` if uv fails or is not available
  - Users are informed at each step which installer is being used and if a retry is happening
  - Note: Some scientific dependencies (e.g., cellxgene-census) may not yet support Python 3.12. If you encounter installation errors, try using Python 3.9 or 3.10. (The pip installation might also still succeed in these cases.)
- All required dependencies are now listed in setup.cfg under install_requires -> Installing gget with `pip install .` or `uv pip install .` will automatically install all dependencies

**Version ≥ 0.29.1** (Apr 21, 2025):

- [`gget mutate`](mutate.md):
  - gget mutate has been simplified to focus on taking as input a list of mutations and associated reference genome with corresponding annotation information, and produce as output the sequences with the mutation incorporated and a short region of surrounding context. For the full functionality of the previous version and how it integrates in the context of a novel variant screening pipeline, visit the varseek repository being developed by members of the gget team at https://github.com/pachterlab/varseek.git.
  - Added additional information to returned data frames as described here: https://github.com/scverse/gget/pull/169
- [`gget cosmic`](cosmic.md):
  - Major restructuring of the `gget cosmic` module to adhere to new login requirements set by COSMIC
  - New arguments `email` and `password` were added to allow the user to manually enter their login credentials without required input for data download
  - Default changed: `gget_mutate=False`
  - Deprecated argument: `entity`
  - Argument `mutation_class` is now `cosmic_project`
- [`gget bgee`](bgee.md):
  - `type="orthologs"` is now the default, removing the need to specify the `type` argument when calling orthologs
  - Allow querying multiple genes at once.
- [`gget diamond`](diamond.md):
  - Now supports translated alignment of nucleotide sequences to amino acid reference sequences using the `--translated` flag.
- [`gget elm`](elm.md):
  - Improved server error handling.

**Version ≥ 0.29.0** (Sep 25, 2024):

- **New modules:**
  - [`gget cbio`](cbio.md)
  - [`gget opentargets`](opentargets.md)
  - [`gget bgee`](bgee.md)
- **[`gget enrichr`](./enrichr.md) now also supports species other than human and mouse (fly, yeast, worm, and fish) via [modEnrichR](https://maayanlab.cloud/modEnrichr/)**
- [`gget mutate`](./mutate.md):\
  `gget mutate` will now merge identical sequences in the final file by default. Mutation creation was vectorized to decrease runtime. Improved flanking sequence check for non-substitution mutations to make sure no wildtype kmer is retained in the mutation-containing sequence. Addition of several new arguments to customize sequence generation and output.
- [`gget cosmic`](./cosmic.md):\
  Added support for targeted as well as gene screens. The CSV file created for gget mutate now also contains protein mutation info.
- [`gget ref`](./ref.md):\
  Added out file option.
- [`gget info`](./info.md) and [`gget seq`](./seq.md):\
  Switched to Ensembl POST API to increase speed (nothing changes in front end).
- Other "behind the scenes" changes:
  - Unit tests reorganized to increase speed and decrease code
  - Requirements updated to [allow newer mysql-connector versions](https://github.com/scverse/gget/pull/159)
  - [Support Numpy>= 2.0](https://github.com/scverse/gget/issues/157)

**Version ≥ 0.28.6** (Jun 2, 2024):

- **New module: [`gget mutate`](./mutate.md)**
- [`gget cosmic`](./cosmic.md): You can now download entire COSMIC databases using the argument `download_cosmic` argument
- [`gget ref`](./ref.md): Can now fetch the GRCh37 genome assembly using `species='human_grch37'`
- [`gget search`](./search.md): Adjust access of human data to the structure of Ensembl release 112 (fixes [issue 129](https://github.com/scverse/gget/issues/129))

~~**Version ≥ 0.28.5** (May 29, 2024):~~

- Yanked due to logging bug in `gget.setup("alphafold")` + inversion mutations in `gget mutate` only reverse the string instead of also computing the complementary strand

**Version ≥ 0.28.4** (January 31, 2024):

- [`gget setup`](./setup.md): Fix bug with filepath when running `gget.setup("elm")` on Windows OS.

**Version ≥ 0.28.3** (January 22, 2024):

- **[`gget search`](./search.md) and [`gget ref`](./ref.md) now also support fungi 🍄, protists 🌝, and invertebrate metazoa 🐝 🐜 🐌 🐙 (in addition to vertebrates and plants)**
- **New module: [`gget cosmic`](./cosmic.md)**
- [`gget enrichr`](./enrichr.md): Fix duplicate scatter dots in plot when pathway names are duplicated
- [`gget elm`](./elm.md):
  - Changed ortho results column name 'Ortholog_UniProt_ID' to 'Ortholog_UniProt_Acc' to correctly reflect the column contents, which are UniProt Accessions. 'UniProt ID' was changed to 'UniProt Acc' in the documentation for all `gget` modules.
  - Changed ortho results column name 'motif_in_query' to 'motif_inside_subject_query_overlap'.
  - Added interaction domain information to results (new columns: "InteractionDomainId", "InteractionDomainDescription", "InteractionDomainName").
  - The regex string for regular expression matches was encapsulated as follows: "(?=(regex))" (instead of directly passing the regex string "regex") to enable capturing all occurrences of a motif when the motif length is variable and there are repeats in the sequence ([https://regex101.com/r/HUWLlZ/1](https://regex101.com/r/HUWLlZ/1)).
- [`gget setup`](./setup.md): Use the `out` argument to specify a directory the ELM database will be downloaded into. Completes [this feature request](https://github.com/scverse/gget/issues/119).
- [`gget diamond`](./diamond.md): The DIAMOND command is now run with `--ignore-warnings` flag, allowing niche sequences such as amino acid sequences that only contain nucleotide characters and repeated sequences. This is also true for DIAMOND alignments performed within [`gget elm`](./elm.md).
- **[`gget ref`](./ref.md) and [`gget search`](./search.md) back-end change: the current Ensembl release is fetched from the new [release file](https://ftp.ensembl.org/pub/VERSION) on the Ensembl FTP site to avoid errors during uploads of new releases.**
- [`gget search`](./search.md):
  - FTP link results (`--ftp`) are saved in txt file format instead of json.
  - Fix URL links to Ensembl gene summary for species with a subspecies name and invertebrates.
- [`gget ref`](./ref.md):
  - Back-end changes to increase speed
  - New argument: `list_iv_species` to list all available invertebrate species (can be combined with the `release` argument to fetch all species available from a specific Ensembl release)

**Version ≥ 0.28.2** (November 15, 2023):

- [`gget info`](./info.md): Return a logging error message when the NCBI server fails for a reason other than a fetch fail (this is an error on the server side rather than an error with `gget`)
- Replace deprecated 'text' argument to find()-type methods whenever used with dependency `BeautifulSoup`
- [`gget elm`](elm.md): Remove false positive and true negative instances from returned results
- [`gget elm`](elm.md): Add `expand` argument

**Version ≥ 0.28.0** (November 5, 2023):

- Updated documentation of [`gget muscle`](./muscle.md) to add a tutorial on how to visualize sequences with varying sequence name lengths + slight change to returned visualization so it's a bit more robust to varying sequence names
- [`gget muscle`](./muscle.md) now also allows a list of sequences as input (as an alternative to providing the path to a FASTA file)
- Allow missing gene filter for [`gget cellxgene`](cellxgene.md)  (fixes [bug](https://github.com/scverse/gget/issues/110))
- [`gget seq`](./seq.md): Allow missing gene names (fixes [https://github.com/scverse/gget/issues/107](https://github.com/scverse/gget/issues/107))
- **[`gget enrichr`](enrichr.md): Use new arguments `kegg_out` and `kegg_rank` to create an image of the KEGG pathway with the genes from the enrichment analysis highlighted (thanks to [this PR](https://github.com/scverse/gget/pull/106) by [Noriaki Sato](https://github.com/noriakis))**
- **New modules: [`gget elm`](elm.md) and [`gget diamond`](diamond.md)**

**Version ≥ 0.27.9** (August 7, 2023):

- **[`gget enrichr`](enrichr.md): Use new argument `background_list` to provide a list of background genes**
- [`gget search`](search.md) now also searches [Ensembl](https://ensembl.org/) synonyms (in addition to gene descriptions and names) to return more comprehensive search results (thanks to [Samuel Klein](https://github.com/KleinSamuel) for the [suggestion](https://github.com/scverse/gget/issues/90))

**Version ≥ 0.27.8** (July 12, 2023):

- **[`gget search`](search.md): Specify the Ensembl release from which information is fetched with new argument `-r` `--release`**
- Fixed [bug](https://github.com/scverse/gget/issues/91) in [`gget pdb`](pdb.md) (this bug was introduced in version 0.27.5)

**Version ≥ 0.27.7** (May 15, 2023):

- Moved dependencies for modules [`gget gpt`](gpt.md) and [`gget cellxgene`](cellxgene.md) from automatically installed requirements to [`gget setup`](setup.md).
- Updated [`gget alphafold`](alphafold.md) dependencies for compatibility with Python >= 3.10.
- Added `census_version` argument to [`gget cellxgene`](cellxgene.md).

**Version ≥ 0.27.6** (May 1, 2023) (YANKED due to problems with dependencies -> replaced with version 0.27.7):

- **Thanks to PR by [Tomás Di Domenico](https://github.com/tdido): [`gget search`](search.md) can now also query plant 🌱 Ensembl IDs.**
- **New module: [`gget cellxgene`](cellxgene.md)**

**Version ≥ 0.27.5** (April 6, 2023):

- Updated [`gget search`](search.md) to function correctly with new [Pandas](https://pypi.org/project/pandas/2.0.0/) version 2.0.0 (released on April 3rd, 2023) as well as older versions of Pandas
- Updated [`gget info`](info.md) with new flags `uniprot` and `ncbi` which allow turning off results from these databases independently to save runtime (note: flag `ensembl_only` was deprecated)
- All gget modules now feature a `-q / --quiet` (Python: `verbose=False`) flag to turn off progress information

**Version ≥ 0.27.4** (March 19, 2023):

- **New module: [`gget gpt`](gpt.md)**

**Version ≥ 0.27.3** (March 11, 2023):

- [`gget info`](info.md) excludes PDB IDs by default to increase speed (PDB results can be included using flag `--pdb` / `pdb=True`).

**Version ≥ 0.27.2** (January 1, 2023):

- Updated [`gget alphafold`](alphafold.md) to [DeepMind's AlphaFold v2.3.0](https://github.com/deepmind/alphafold/releases/tag/v2.3.0) (including new arguments `multimer_for_monomer` and `multimer_recycles`)

**Version ≥ 0.27.0** (December 10, 2022):

- Updated [`gget alphafold`](alphafold.md) to match recent changes by DeepMind
- Updated version number to match [gget's creator](https://github.com/lauraluebbert)'s age following a long-standing Pachter lab tradition

**Version ≥ 0.3.13** (November 11, 2022):

- Reduced runtime for [`gget enrichr`](enrichr.md) and [`gget archs4`](archs4.md) when used with Ensembl IDs

**Version ≥ 0.3.12** (November 10, 2022):

- [`gget info`](info.md) now also returns subcellular localisation data from UniProt
- New [`gget info`](info.md) flag `ensembl_only` returns only Ensembl results
- Reduced runtime for [`gget info`](info.md) and [`gget seq`](seq.md)

**Version ≥ 0.3.11** (September 7, 2022):

- **New module: [`gget pdb`](pdb.md)**

**Version ≥ 0.3.10** (September 2, 2022):

- [`gget alphafold`](alphafold.md) now also returns pLDDT values for generating plots from output without rerunning the program (also see the [gget alphafold FAQ](https://github.com/scverse/gget/discussions/39))

**Version ≥ 0.3.9** (August 25, 2022):

- Updated openmm installation instructions for [`gget alphafold`](alphafold.md)

**Version ≥ 0.3.8** (August 12, 2022):

- Fixed mysql-connector-python version requirements

**Version ≥ 0.3.7** (August 9, 2022):

- **NOTE:** The [Ensembl FTP site](http://ftp.ensembl.org/pub/) changed its structure on August 8, 2022. Please upgrade to `gget` version ≥ 0.3.7 if you use [`gget ref`](ref.md)

**Version ≥ 0.3.5** (August 6, 2022):

- **New module: [`gget alphafold`](alphafold.md)**

**Version ≥ 0.2.6** (July 7, 2022):

- **[`gget ref`](ref.md) now supports plant genomes! 🌱**

**Version ≥ 0.2.5** (June 30, 2022):

- **NOTE:** [UniProt](https://www.uniprot.org/) changed the structure of their API on June 28, 2022. Please upgrade to `gget` version ≥ 0.2.5 if you use any of the modules querying data from UniProt ([`gget info`](info.md) and [`gget seq`](seq.md)).

**Version ≥ 0.2.3:** (June 26, 2022):

- JSON is now the default output format for the command-line interface for modules that previously returned data frame (CSV) format by default (the output can be converted to data frame/CSV using flag `[-csv][--csv]`). Data frame/CSV remains the default output for Jupyter Lab / Google Colab (and can be converted to JSON with `json=True`).
- For all modules, the first required argument was converted to a positional argument and should not be named anymore in the command-line, e.g. `gget ref -s human` &rarr; `gget ref human`.
- `gget info`: `[--expand]` is deprecated. The module will now always return all of the available information.
- Slight changes to the output returned by `gget info`, including the return of versioned Ensembl IDs.
- `gget info` and `gget seq` now support 🪱 WormBase and 🪰 FlyBase IDs.
- `gget archs4` and `gget enrichr` now also take Ensembl IDs as input with added flag `[-e][--ensembl]` (`ensembl=True` in Jupyter Lab / Google Colab).
- `gget seq` argument `seqtype` was replaced by flag `[-t][--translate]` (`translate=True/False` in Jupyter Lab / Google Colab) which will return either nucleotide (`False`) or amino acid (`True`) sequences.
- `gget search` argument `seqtype` was renamed to `id_type` for clarity (still taking the same arguments 'gene' or 'transcript').
