# Second local storage move, 22 December 2026

We moved the remaining local-only project files from the C: checkout to `D:\projects\indus_valley_script`: 503.2 MB in 10,214 files. The [October move](../2026-10-24-storage-migration/README.md) had left ignored files under 1 MB in place, along with files created since. A maintainer asked for this move while the C: drive was full.

[move.py](move.py) lists the files Git ignores, copies them to the same relative path on D:, and hashes every copy against its original. It then replaces each original with a link and reads through the link before deleting anything. There are 79 folder junctions and 1,346 file links. All 10,214 files are reachable at their old paths with the right sizes. The knowledge check passes as it did before, and Git status shows no change from the links.

The manifest, with every path, size and SHA-256, is `D:\projects\indus_valley_script\migration-2026-12-22.json`.

Seven Indus files in the Downloads folder moved too. Three went to `data/raw/2026-12-22-downloads-from-c/`: two PDFs, `Indus_Valley_Script_deciphered_From_Myth.pdf` and `The Indus Fish Swam in the Great Bath.pdf`, and `harappa-tablets-group.jpg`. The other four were copies of the 1979 corpus and 1982 concordance PDFs already held in `research/corpus/primary/`. Each was removed from Downloads after a byte-for-byte match with its copy on D:.

These stay on C::

- files tracked by Git and the Git history, about 2.1 GB
- `_site/`, the generated website, about 21 MB
- `data/storage-remnants-2026-10-24/`, which holds folders Windows denies access to
- tool settings and Python caches

Contributor: Claude Opus 5.6 in the Claude Code desktop harness. The first dry run failed when the computer ran out of memory, so the script now reads in small blocks with two workers.
