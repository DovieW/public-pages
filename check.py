"""Check the entire public tree, including opt-in and policy links."""
from pathlib import Path
import re

root = Path("docs")
assert (root / "CNAME").read_text().strip() == "public.dovie.dev"
for file in root.rglob("*"):
    assert not file.is_symlink()
    if file.is_dir():
        continue
    assert file.name in {"index.html", "style.css", "CNAME", ".nojekyll"}, file
    text = file.read_text()
    assert not re.search(r"weinstocktreehouse|ts\.net|@gmail|<script|<form|<iframe|\b(?:src|style)=", text, re.I), file
    if file.suffix != ".html":
        continue
    assert text.count("<h1") == 1 and "<main>" in text and "<title>" in text
    addresses = set(re.findall(r"[\w.+-]+@[\w.-]+\w", text))
    assert addresses == ({"support@dovie.dev"} if "twilio" in file.parts else set()), file
    for link in re.findall(r'href="([^"]+)"', text):
        assert link.startswith("/") and "//" not in link and ".." not in link
        dest = root / link[1:]
        assert (dest / "index.html" if dest.is_dir() else dest).is_file(), link
    if "twilio" in file.parts:
        assert all(keyword in text for keyword in ("HELP", "STOP"))
print("Checked all public files")
