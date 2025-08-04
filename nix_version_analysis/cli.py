"""Command-line interface for nix-version-analysis."""

import argparse
import subprocess
import sys
from datetime import UTC, datetime
from pathlib import Path

from .analyzer import analyze_versions, print_analysis
from .downloader import download_last_week


def main() -> None:
    """Execute the main CLI entry point."""
    parser = argparse.ArgumentParser(
        description="Analyze Nix and Lix version usage from Fastly CDN logs",
    )
    subparsers = parser.add_subparsers(dest="command", help="Available commands")

    # Download command
    download_parser = subparsers.add_parser(
        "download",
        help="Download log files from S3",
    )
    download_parser.add_argument(
        "--output-dir",
        type=Path,
        default=Path("last-week"),
        help="Output directory (default: ./last-week)",
    )
    download_parser.add_argument(
        "--end-date",
        type=lambda s: datetime.strptime(s, "%Y-%m-%d").replace(tzinfo=UTC),
        help="End date for the week (YYYY-MM-DD)",
    )

    # Analyze command
    analyze_parser = subparsers.add_parser(
        "analyze",
        help="Analyze downloaded log files",
    )
    analyze_parser.add_argument(
        "--log-dir",
        type=Path,
        default=Path("last-week"),
        help="Directory containing log files (default: ./last-week)",
    )

    # All command (download + analyze)
    all_parser = subparsers.add_parser(
        "all",
        help="Download and analyze in one step",
    )
    all_parser.add_argument(
        "--output-dir",
        type=Path,
        default=Path("last-week"),
        help="Output directory (default: ./last-week)",
    )

    args = parser.parse_args()

    if args.command == "download":
        try:
            output_dir, count = download_last_week(
                output_dir=args.output_dir,
                end_date=args.end_date,
            )
            print(f"\nSuccessfully downloaded {count} files to {output_dir}")
        except subprocess.CalledProcessError as e:
            print(f"Error downloading files: {e}", file=sys.stderr)
            sys.exit(1)
        except OSError as e:
            print(f"Error accessing files: {e}", file=sys.stderr)
            sys.exit(1)

    elif args.command == "analyze":
        try:
            results = analyze_versions(args.log_dir)
            print_analysis(results)
        except ValueError as e:
            print(f"Error analyzing files: {e}", file=sys.stderr)
            sys.exit(1)
        except OSError as e:
            print(f"Error accessing files: {e}", file=sys.stderr)
            sys.exit(1)

    elif args.command == "all":
        try:
            output_dir, count = download_last_week(output_dir=args.output_dir)
            print(f"\nSuccessfully downloaded {count} files")
            print("\nStarting analysis...")
            results = analyze_versions(output_dir)
            print_analysis(results)
        except (subprocess.CalledProcessError, ValueError, OSError) as e:
            print(f"Error: {e}", file=sys.stderr)
            sys.exit(1)

    else:
        parser.print_help()
        sys.exit(1)


if __name__ == "__main__":
    main()
