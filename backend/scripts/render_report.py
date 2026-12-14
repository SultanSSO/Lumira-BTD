"""Render docs/LAPORAN-PENGERJAAN.md menjadi HTML cetak dan PDF.

Jalankan dari backend/: .venv/bin/python scripts/render_report.py
"""

import os
import shutil
import subprocess
import sys
from pathlib import Path

import markdown

ROOT = Path(__file__).resolve().parent.parent.parent
SOURCE = ROOT / "docs" / "LAPORAN-PENGERJAAN.md"
HTML_OUT = ROOT / "docs" / "LAPORAN-PENGERJAAN.html"
PDF_OUT = ROOT / "docs" / "LAPORAN-PENGERJAAN.pdf"

CSS = """
@page { size: A4; margin: 18mm 16mm 20mm 16mm; }
* { box-sizing: border-box; }
body {
  font-family: "DejaVu Sans", "Liberation Sans", system-ui, sans-serif;
  font-size: 9.6pt; line-height: 1.55; color: #1b1f1c; margin: 0;
  -webkit-print-color-adjust: exact; print-color-adjust: exact;
}
h1 { font-size: 20pt; margin: 0 0 4pt; color: #18221d; letter-spacing: -0.01em; }
h1 + p strong { color: #b0441f; }
h2 {
  font-size: 13pt; margin: 22pt 0 8pt; padding-bottom: 4pt;
  border-bottom: 1.5pt solid #b0441f; color: #18221d;
  page-break-after: avoid;
}
h3 { font-size: 10.5pt; margin: 14pt 0 6pt; color: #8e3415; page-break-after: avoid; }
p { margin: 0 0 7pt; }
ul, ol { margin: 0 0 8pt; padding-left: 16pt; }
li { margin-bottom: 3pt; }
table {
  width: 100%; border-collapse: collapse; margin: 8pt 0 12pt;
  font-size: 8.5pt; page-break-inside: avoid;
}
th {
  background: #18221d; color: #fbf8f1; text-align: left;
  padding: 5pt 6pt; font-weight: 600; font-size: 8pt;
  text-transform: uppercase; letter-spacing: 0.04em;
}
td { padding: 5pt 6pt; border-bottom: 0.5pt solid #d8d0c0; vertical-align: top; }
tr:nth-child(even) td { background: #f7f3e9; }
code {
  font-family: "DejaVu Sans Mono", monospace; font-size: 8.3pt;
  background: #efe9db; padding: 0.5pt 3pt; border-radius: 2pt;
}
pre {
  background: #18221d; color: #e8e1d3; padding: 9pt 11pt; border-radius: 2pt;
  font-size: 8pt; line-height: 1.45; overflow-x: auto; margin: 6pt 0 10pt;
  page-break-inside: avoid;
}
pre code { background: none; color: inherit; padding: 0; font-size: 8pt; }
blockquote {
  margin: 8pt 0; padding: 6pt 10pt; border-left: 2.5pt solid #c08a2d;
  background: #f7f3e9; color: #4a524c; font-size: 9pt;
}
hr { border: none; border-top: 0.5pt solid #d8d0c0; margin: 16pt 0; }
strong { color: #18221d; }
a { color: #b0441f; text-decoration: none; }
h2 { page-break-before: auto; }
"""


def main() -> int:
    if not SOURCE.exists():
        print(f"Sumber tidak ditemukan: {SOURCE}", file=sys.stderr)
        return 1

    text = SOURCE.read_text(encoding="utf-8")
    body = markdown.markdown(
        text,
        extensions=["tables", "fenced_code", "sane_lists", "attr_list"],
    )
    html = f"""<!DOCTYPE html>
<html lang="id"><head><meta charset="utf-8">
<title>Laporan Pengerjaan MVP Lumira</title>
<style>{CSS}</style></head><body>{body}</body></html>"""

    HTML_OUT.write_text(html, encoding="utf-8")
    print(f"HTML: {HTML_OUT}")

    binary = shutil.which("soffice") or shutil.which("libreoffice") or "/snap/bin/libreoffice"
    if not os.path.exists(binary):
        print("LibreOffice tidak ditemukan; HTML tetap tersedia.", file=sys.stderr)
        return 1
    try:
        subprocess.run(
            [
                binary,
                "--headless",
                "--convert-to",
                "pdf",
                "--outdir",
                str(PDF_OUT.parent),
                str(HTML_OUT),
            ],
            check=True,
            capture_output=True,
            timeout=300,
        )
        print(f"PDF : {PDF_OUT} ({PDF_OUT.stat().st_size // 1024} KB)")
    except (subprocess.CalledProcessError, FileNotFoundError, subprocess.TimeoutExpired) as error:
        print(f"PDF gagal dibuat: {error}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
