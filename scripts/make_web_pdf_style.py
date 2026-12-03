import re
import sys
from pathlib import Path

root = Path(".")
outdir = root / "build" / "pdf-html-style"
outdir.mkdir(parents=True, exist_ok=True)

css = r"""
<style>
@page { size: A4; margin: 11mm 13mm 13mm 13mm; }
* { -webkit-print-color-adjust: exact !important; print-color-adjust: exact !important; }
html { font-size: 10.5pt; }
body {
  background: #ffffff !important;
  color: #263238 !important;
  font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Arial, sans-serif !important;
  line-height: 1.5 !important;
  margin: 0 !important;
  padding: 0 !important;
}
body.toc2 { padding-left: 0 !important; padding-right: 0 !important; }
#header, #content, #footnotes, #footer {
  max-width: 100% !important;
  width: auto !important;
  margin: 0 auto !important;
  padding-left: 0 !important;
  padding-right: 0 !important;
}
#header > h1:first-child {
  color: #0b6f9c !important;
  font-size: 2.25em !important;
  font-weight: 650 !important;
  letter-spacing: -0.02em !important;
  border-bottom: 3px solid #0b6f9c !important;
  padding: 0 0 .35em 0 !important;
  margin: .15em 0 .55em !important;
}
h1, h2, h3, h4, h5, h6, #toctitle {
  font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Arial, sans-serif !important;
  color: #0b6f9c !important;
  font-weight: 650 !important;
  letter-spacing: -0.01em !important;
}
h2 { font-size: 1.62em !important; margin-top: 1.1em !important; }
h3 { font-size: 1.30em !important; }
h4 { font-size: 1.10em !important; }
p, li, td.content, dd { font-size: 1em !important; }
#toc, #toc.toc2 {
  position: static !important;
  width: auto !important;
  height: auto !important;
  overflow: visible !important;
  background: #f3f8fb !important;
  border: 1px solid #d6e5ee !important;
  border-radius: 8px !important;
  padding: 12px 16px !important;
  margin: 0 0 18px 0 !important;
}
#toc a { color: #285d78 !important; }
#toctitle { margin: 0 0 6px 0 !important; font-size: 1.15em !important; }
.sect1 { padding-bottom: .7em !important; }
.sect1 + .sect1 {
  border-top: 1px solid #e1e8ed !important;
  padding-top: .5em !important;
}
a { color: #0b6f9c !important; }
table.tableblock, table {
  border-collapse: collapse !important;
  width: 100% !important;
  border: 1px solid #d8e1e7 !important;
  margin: .8em 0 1.2em !important;
}
table thead { background: #eef5f8 !important; }
table th {
  color: #274a5d !important;
  font-weight: 700 !important;
}
table th, table td { border: 1px solid #d8e1e7 !important; padding: 7px 9px !important; }
.admonitionblock > table { border: 0 !important; background: transparent !important; }
.admonitionblock > table td.icon { width: 64px !important; border: 0 !important; }
.admonitionblock > table td.content {
  background: #f2f8fb !important;
  color: #263238 !important;
  border: 0 !important;
  border-left: 4px solid #0b6f9c !important;
  padding: 10px 14px !important;
}
.sidebarblock {
  background: #f6f8fa !important;
  border: 1px solid #dde5ea !important;
  border-radius: 8px !important;
  padding: 12px 16px !important;
}
.exampleblock > .content {
  background: #fffdf5 !important;
  border: 1px solid #e8e0bf !important;
  border-radius: 8px !important;
  box-shadow: none !important;
}
.listingblock pre, .literalblock pre, pre {
  background: #f7f8f9 !important;
  border: 1px solid #e0e5e8 !important;
  border-radius: 6px !important;
  padding: 10px 12px !important;
  font-size: .92em !important;
}
.imageblock { text-align: center !important; margin: 1em 0 !important; }
.imageblock img {
  max-width: 92% !important;
  max-height: 210mm !important;
  height: auto !important;
  object-fit: contain !important;
}
.imageblock > .title { color: #607d8b !important; text-align: center !important; }
#footer {
  background: transparent !important;
  color: #78909c !important;
  border-top: 1px solid #e1e8ed !important;
  padding-top: 7px !important;
  margin-top: 12px !important;
}
#footer-text { color: #78909c !important; }
blockquote {
  border-left: 4px solid #c8dbe5 !important;
  padding-left: 14px !important;
  color: #455a64 !important;
}
ul, ol { margin-bottom: .75em !important; }
li { margin-bottom: .15em !important; }
h2, h3, h4 { break-after: avoid-page !important; page-break-after: avoid !important; }
table, .admonitionblock, .imageblock, .listingblock, .sidebarblock { break-inside: avoid !important; page-break-inside: avoid !important; }
/* Un listado largo sí se parte: si no, salta entero a la página siguiente y deja una casi vacía. */
.listingblock.largo { break-inside: auto !important; page-break-inside: auto !important; }
.listingblock > .title { break-after: avoid-page !important; page-break-after: avoid !important; }
</style>
"""

# Páginas a preparar: las que se pasen como argumentos (p. ej. session-6), o las de la sesión 2.
for name in sys.argv[1:] or ["session-2", "session-2-taskapp", "session-2-practica"]:
    src = root / "build" / "html" / "fundamentos" / f"{name}.html"
    html = src.read_text()
    html = html.replace("</head>", css + "\n</head>")
    # Marca los listados de más de 30 líneas para que se puedan partir entre páginas.
    def marcar(m):
        return m.group(0).replace('class="listingblock', 'class="listingblock largo', 1) if m.group(0).count("\n") > 30 else m.group(0)
    html = re.sub(r'<div class="listingblock[^"]*">.*?</pre>', marcar, html, flags=re.S)
    (outdir / f"{name}.html").write_text(html)

# Convert the teacher guide markdown to a simple standalone HTML first using pandoc externally.
