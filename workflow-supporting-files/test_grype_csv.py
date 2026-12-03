"""Run with python3 workflow-supporting-files/test_grype_csv.py."""

import csv
import io
import json
from pathlib import Path
import subprocess
import tempfile

workflow = (Path(__file__).resolve().parents[1] /
            ".github/workflows/ci-main-pull-request.yml").read_text()
script = workflow.split("      - name: Generate Grype CSV\n", 1)[1].split(
    "\n      - name:", 1)[0].split("        run: |\n", 1)[1]
match = {
    "artifact": {"name": 'package, "quoted"', "version": "1.0"},
    "vulnerability": {
        "id": "CVE-123", "severity": "High", "dataSource": "https://example.com",
        "fix": {"versions": ["2.0", "3.0"]},
    },
}

with tempfile.TemporaryDirectory() as directory:
    report = Path(directory) / "grype-scan.json"
    for matches in ([match], []):
        report.write_text(json.dumps({"matches": matches}))
        subprocess.run(["bash", "-e", "-c", script], cwd=directory, check=True)
        rows = list(csv.reader(io.StringIO((Path(directory) / "grype-scan.csv").read_text())))
        assert rows[0] == ["package", "installed_version", "fixed_versions",
                           "vulnerability", "severity", "url"]
        assert rows[1:] == ([['package, "quoted"', "1.0", "2.0, 3.0", "CVE-123",
                              "High", "https://example.com"]] if matches else [])
