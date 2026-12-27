"""Build the self-contained public form using the exported trees from the API."""
from pathlib import Path
import re

base = Path(__file__).resolve().parents[1]
worker = (base / "worker" / "index.js").read_text()
form = (base / "worker" / "form.html").read_text()

# Reuse the fitted values, field checks and tree traversal. No server calls are needed.
parameters = worker[:worker.index("const html = ")]
scorer = worker[worker.index("function check(row)"):worker.index("export default {")]
scorer = scorer.replace("export function predict(row)", "function predict(row)")
assert "const forest =" in parameters and "function predict(row)" in scorer
form = form.replace("<script>", "<script>\n" + parameters + scorer)
start = form.index("    const res=await fetch(")
stop = form.index("    value.textContent=data.score", start)
form = form[:start] + """    const error = check(row);
    if (error) throw new Error(error);
    const data = predict(row);
""" + form[stop:]
form = form.replace("async function score(", "function score(")
form = form.replace("let serial=0, selected=", "let selected=").replace("  serial++;", "")
form = form.replace("const current=serial, row={};", "const row={};")
form = form.replace("    if(current!==serial)return;\n", "").replace("if(current===serial)submit", "submit")
form = re.sub(r'<p><a href="/health".*?</a></p>',
              '<p>Scoring runs in this browser. Your entries stay on this device.</p>', form)
form = form.replace('<meta charset="utf-8">', '''<meta charset="utf-8">
<meta http-equiv="Content-Security-Policy" content="default-src 'none'; script-src 'unsafe-inline'; style-src 'unsafe-inline'; img-src data:; base-uri 'none'; form-action 'none'">''')
assert 'fetch(' not in form and 'href="/health"' not in form and 'serial' not in form
out = base / "docs"
out.mkdir(exist_ok=True)
(out / "index.html").write_text(form, encoding="utf-8")
