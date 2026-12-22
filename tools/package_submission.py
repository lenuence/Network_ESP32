"""Build a public source ZIP from committed Git files, never local credentials."""
import argparse
import hashlib
from pathlib import Path
import subprocess
import zipfile

ROOT = Path(__file__).resolve().parents[1]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=ROOT / "output/submission")
    args = parser.parse_args()
    output = args.output.resolve()
    output.mkdir(parents=True, exist_ok=True)
    archive = output / "Network_ESP32_Team16_submission.zip"
    subprocess.run(["git", "archive", "--format=zip", "--prefix=Network_ESP32/",
                    "--output=" + str(archive), "HEAD"], cwd=ROOT, check=True)
    with zipfile.ZipFile(archive) as bundle:
        if bundle.testzip() is not None:
            raise RuntimeError("Archive integrity check failed")
        for name in bundle.namelist():
            if name.endswith(("/firmware/ap_config.json", "/firmware/allowed_macs.json")):
                raise RuntimeError("Private configuration unexpectedly tracked; do not distribute archive")
        assert "Network_ESP32/README.md" in bundle.namelist()
        assert "Network_ESP32/docs/design-report.pdf" in bundle.namelist()
    commit = subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=ROOT, text=True).strip()
    digest = hashlib.sha256(archive.read_bytes()).hexdigest()
    (output / "SHA256SUMS.txt").write_text(digest + "  " + archive.name + "\n")
    (output / "PACKAGE-INFO.txt").write_text(
        "Repository: https://github.com/lenuence/Network_ESP32\nCommit: " + commit +
        "\nRead docs/submission-status.md for remaining rehearsal and CMS checks.\n"
        "Performance results include visual contact estimates with stated uncertainty. Credentials/registrations are local only.\n")
    print(archive)
    print("Archive verified; source commit " + commit)


if __name__ == "__main__":
    main()
