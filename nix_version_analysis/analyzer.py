"""Analyze Nix and Lix versions from log files."""

import json
import re
import subprocess
from collections import Counter, defaultdict
from multiprocessing import Pool, cpu_count
from pathlib import Path
from typing import Any


def process_log_file(log_path: Path) -> list[str]:
    """Process a single compressed log file and extract Nix/Lix versions.

    Args:
        log_path: Path to compressed log file

    Returns:
        List of version strings (e.g., "Nix/2.18", "Lix/2.90", "DeterminateNix/2.18")

    """
    # Match Nix/Lix versions and check for DeterminateNix
    version_pattern = re.compile(r"(Nix|Lix)/(\d+\.\d+)(?:\.\d+)?(?:-[a-zA-Z0-9]+)?")
    det_pattern = re.compile(r"DeterminateNix/")
    versions: list[str] = []

    try:
        process = subprocess.Popen(  # noqa: S603
            ["zstdcat", str(log_path)],  # noqa: S607
            stdout=subprocess.PIPE,
            stderr=subprocess.DEVNULL,
            text=True,
        )

        if process.stdout is None:
            return versions

        for line in process.stdout:
            try:
                data = json.loads(line)
                user_agent = data.get("request_user_agent", "")
                match = version_pattern.search(user_agent)
                if match:
                    tool, major_minor = match.groups()
                    # Check if this is DeterminateNix
                    if det_pattern.search(user_agent):
                        versions.append(f"DeterminateNix/{major_minor}")
                    else:
                        versions.append(f"{tool}/{major_minor}")
            except json.JSONDecodeError:
                continue

        process.wait()
    except (OSError, subprocess.SubprocessError):
        return []
    else:
        return versions


def analyze_versions(log_dir: Path) -> dict[str, Any]:
    """Analyze all log files in a directory.

    Args:
        log_dir: Directory containing .log.zst files

    Returns:
        Dictionary with analysis results

    """
    log_files = list(log_dir.glob("*.log.zst"))

    if not log_files:
        msg = "No log files found!"
        raise ValueError(msg)

    # Extract date range from filenames
    dates = []
    for f in log_files:
        # Extract date from filename like "2025-07-29T00:00:00.000-xxx.log.zst"
        date_part = f.name.split("T")[0]
        dates.append(date_part)

    date_range = f"{min(dates)} to {max(dates)}" if dates else "Unknown"

    print(f"Processing {len(log_files)} log files...")

    # Process files in parallel
    with Pool(processes=cpu_count()) as pool:
        all_versions: list[str] = []
        for versions in pool.imap_unordered(process_log_file, log_files):
            all_versions.extend(versions)

    # Count occurrences
    version_counts = Counter(all_versions)

    # Separate Nix, Lix, and DeterminateNix
    nix_versions: dict[str, int] = defaultdict(int)
    lix_versions: dict[str, int] = defaultdict(int)
    det_versions: dict[str, int] = defaultdict(int)

    for version, count in version_counts.items():
        if version.startswith("DeterminateNix/"):
            det_versions[version] += count
        elif version.startswith("Nix/"):
            nix_versions[version] += count
        elif version.startswith("Lix/"):
            lix_versions[version] += count

    return {
        "total_requests": len(all_versions),
        "nix_total": sum(nix_versions.values()),
        "lix_total": sum(lix_versions.values()),
        "det_total": sum(det_versions.values()),
        "nix_versions": dict(nix_versions),
        "lix_versions": dict(lix_versions),
        "det_versions": dict(det_versions),
        "sample_size": len(log_files),
        "date_range": date_range,
    }


def print_analysis(results: dict[str, Any]) -> None:
    """Print analysis results in a formatted way.

    Args:
        results: Analysis results from analyze_versions

    """
    total = int(results["total_requests"])
    nix_total = int(results["nix_total"])
    lix_total = int(results["lix_total"])
    det_total = int(results["det_total"])
    sample_size = int(results["sample_size"])

    print("\n" + "=" * 60)
    print("NIX AND LIX VERSION ANALYSIS")
    print("=" * 60)

    print(f"\nDate range: {results.get('date_range', 'Unknown')}")
    print(f"Total requests: {total:,}")
    print(f"Sample: {sample_size} files")

    print("\nOverall Usage Summary:")
    print("-" * 50)
    print(f"Nix: {nix_total:,} ({nix_total/total*100:6.2f}%)")
    print(f"DeterminateNix: {det_total:,} ({det_total/total*100:6.2f}%)")
    print(f"Lix: {lix_total:,} ({lix_total/total*100:6.2f}%)")

    # Top Nix versions
    nix_versions = dict(results["nix_versions"])
    if nix_versions:
        print("\nTop 30 Nix major.minor versions:")
        print("-" * 50)
        sorted_nix = sorted(nix_versions.items(), key=lambda x: x[1], reverse=True)
        for i, (version, count) in enumerate(sorted_nix[:30], 1):
            percentage = (count / total) * 100
            print(f"{i:2d}. {version:12s} {count:8,d} ({percentage:5.2f}%)")

    # Top DeterminateNix versions
    det_versions = dict(results["det_versions"])
    if det_versions:
        print("\nTop 30 DeterminateNix major.minor versions:")
        print("-" * 50)
        sorted_det = sorted(det_versions.items(), key=lambda x: x[1], reverse=True)
        for i, (version, count) in enumerate(sorted_det[:30], 1):
            percentage = (count / total) * 100
            print(f"{i:2d}. {version:20s} {count:8,d} ({percentage:5.2f}%)")

    # Top Lix versions
    lix_versions = dict(results["lix_versions"])
    if lix_versions:
        print("\nTop 30 Lix major.minor versions:")
        print("-" * 50)
        sorted_lix = sorted(lix_versions.items(), key=lambda x: x[1], reverse=True)
        for i, (version, count) in enumerate(sorted_lix[:30], 1):
            percentage = (count / total) * 100
            print(f"{i:2d}. {version:12s} {count:8,d} ({percentage:5.2f}%)")
