# Nix Version Analysis

Analyze Nix and Lix version usage from Fastly CDN logs for cache.nixos.org.

## Example output

```
Processing 54 log files...

Processing 54 log files...

============================================================
NIX AND LIX VERSION ANALYSIS
============================================================

Date range: 2025-07-29 to 2025-08-04
Total requests: 16,063,644
Sample: 54 files

Overall Usage Summary:
--------------------------------------------------
Nix: 15,434,888 ( 96.09%)
DeterminateNix: 305,521 (  1.90%)
Lix: 323,235 (  2.01%)

Top 30 Nix major.minor versions:
--------------------------------------------------
 1. Nix/2.28     3,361,132 (20.92%)
 2. Nix/2.30     2,908,417 (18.11%)
 3. Nix/2.18     2,699,252 (16.80%)
 4. Nix/2.24     1,319,292 ( 8.21%)
 5. Nix/2.15     1,233,324 ( 7.68%)
 6. Nix/2.26     1,031,075 ( 6.42%)
 7. Nix/2.29      694,709 ( 4.32%)
 8. Nix/2.17      510,654 ( 3.18%)
 9. Nix/2.23      361,902 ( 2.25%)
10. Nix/2.20      296,762 ( 1.85%)
11. Nix/2.13      212,316 ( 1.32%)
12. Nix/2.22      205,543 ( 1.28%)
13. Nix/2.19      200,031 ( 1.25%)
14. Nix/2.3        92,768 ( 0.58%)
15. Nix/2.25       77,048 ( 0.48%)
16. Nix/2.16       60,340 ( 0.38%)
17. Nix/2.21       41,458 ( 0.26%)
18. Nix/2.8        35,598 ( 0.22%)
19. Nix/2.27       27,796 ( 0.17%)
20. Nix/2.31       27,551 ( 0.17%)
21. Nix/2.11       11,938 ( 0.07%)
22. Nix/2.10        6,562 ( 0.04%)
23. Nix/2.12        4,893 ( 0.03%)
24. Nix/2.14        3,873 ( 0.02%)
25. Nix/2.5         3,179 ( 0.02%)
26. Nix/2.6         2,812 ( 0.02%)
27. Nix/2.9         1,772 ( 0.01%)
28. Nix/2.4         1,229 ( 0.01%)
29. Nix/2.0           833 ( 0.01%)
30. Nix/2.2           460 ( 0.00%)

Top 30 DeterminateNix major.minor versions:
--------------------------------------------------
 1. DeterminateNix/2.30   212,494 ( 1.32%)
 2. DeterminateNix/2.28    56,292 ( 0.35%)
 3. DeterminateNix/2.29    31,675 ( 0.20%)
 4. DeterminateNix/2.27     2,793 ( 0.02%)
 5. DeterminateNix/2.26     2,267 ( 0.01%)

Top 30 Lix major.minor versions:
--------------------------------------------------
 1. Lix/2.93      179,011 ( 1.11%)
 2. Lix/2.91       95,132 ( 0.59%)
 3. Lix/2.94       33,311 ( 0.21%)
 4. Lix/2.92       15,428 ( 0.10%)
 5. Lix/2.90          353 ( 0.00%)
```


## Development

Enter the development shell:

```bash
nix develop
```

This provides Python 3.13, mypy, ruff, and all required tools.

## Usage

### Download logs from the last week

```bash
nix-version-analysis download
```

### Analyze downloaded logs

```bash
nix-version-analysis analyze
```

### Download and analyze in one step

```bash
nix-version-analysis all
```

## Running from source

Within the development shell, run the tool directly:

```bash
python -m nix_version_analysis.cli --help
```

## Code Quality

### Run type checking

```bash
mypy nix_version_analysis
```

### Format and lint code

```bash
ruff format .
ruff check .
```

## Requirements

- Python 3.13+
- AWS CLI configured with access to the Fastly logs S3 bucket
- `zstd` command-line tool for decompressing logs
