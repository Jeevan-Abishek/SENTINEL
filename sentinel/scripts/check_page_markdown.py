from pathlib import Path
import re

for p in sorted(Path("dashboard/pages").glob("*.py")):
    content = p.read_text(encoding="utf-8")
    for m in re.finditer(r'st\.markdown\(\s*(f?""".*?""")\s*,', content, re.DOTALL):
        snippet = m.group(1)
        lines = snippet.split("\n")
        # Check if any line has 4+ spaces of indentation and looks like HTML
        indented_lines = [l for l in lines if l.startswith("    ") and ("<" in l or "style=" in l)]
        if indented_lines:
            print(f"{p.name}: {len(indented_lines)} indented HTML lines in st.markdown call")
            print(f"   First indented line: {indented_lines[0].strip()}")
