"""Download Fastly CDN logs from S3."""

import subprocess
from datetime import UTC, datetime, timedelta
from pathlib import Path


def download_last_week(
    output_dir: Path | None = None,
    end_date: datetime | None = None,
    hours: list[str] | None = None,
) -> tuple[Path, int]:
    """Download log files from the last week.

    Args:
        output_dir: Directory to save files (default: ./last-week)
        end_date: End date for the week (default: today)
        hours: Hours to sample (default: every 3 hours)

    Returns:
        Tuple of (output directory, number of files downloaded)

    """
    if output_dir is None:
        output_dir = Path("last-week")
    output_dir.mkdir(parents=True, exist_ok=True)

    # Clean up old files
    for f in output_dir.glob("*.log.zst"):
        f.unlink()

    if end_date is None:
        end_date = datetime.now(UTC)

    if hours is None:
        hours = ["00", "03", "06", "09", "12", "15", "18", "21"]

    # Last 7 days
    dates = [(end_date - timedelta(days=i)).strftime("%Y-%m-%d") for i in range(7)]

    bucket = "s3://fastly-logs-20220622145016462800000001"
    total_files = 0

    print(f"Downloading samples from last week to {output_dir}")

    for date in dates:
        print(f"\nProcessing {date}...")
        for hour in hours:
            prefix = f"cache.nixos.org/{date}T{hour}:"

            # List files for this hour
            cmd = ["aws", "s3", "ls", f"{bucket}/{prefix}"]
            try:
                result = subprocess.run(  # noqa: S603
                    cmd,
                    capture_output=True,
                    text=True,
                    check=True,
                )
                lines = result.stdout.strip().split("\n")

                if lines and lines[0]:
                    # Get first file
                    first_file = lines[0].split()[-1]

                    print(f"  Downloading {hour}:00 sample ({first_file[:30]}...)")

                    # Download file
                    source = f"{bucket}/cache.nixos.org/{first_file}"
                    dest = output_dir / first_file

                    subprocess.run(  # noqa: S603
                        ["aws", "s3", "cp", source, str(dest), "--no-progress"],  # noqa: S607
                        check=True,
                    )
                    total_files += 1

            except subprocess.CalledProcessError:
                print(f"  No files found for {hour}:00")
                continue

    print(f"\n✓ Downloaded {total_files} files")

    # Show summary
    total_size = sum(f.stat().st_size for f in output_dir.glob("*.log.zst"))
    print(f"✓ Total size: {total_size / (1024**3):.2f} GB")

    return output_dir, total_files
