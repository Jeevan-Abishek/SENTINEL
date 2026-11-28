import re
from pathlib import Path

all_files = list(Path("dashboard").rglob("*.py")) + list(Path("sentinel/dashboard").rglob("*.py"))

print(f"Scanning {len(all_files)} files for CSS blocks in f-strings with unescaped braces...")

found_issues = []
for p in all_files:
    if "__pycache__" in str(p):
        continue
    content = p.read_text(encoding="utf-8")
    
    # Find all f-strings that might have CSS: f"""...<style>...""" or similar
    # Simple check: search for lines inside f""" that look like CSS rules: e.g. "  color:" or "  background:"
    # between f""" and """
    fstring_matches = re.finditer(r'f"""(.*?)"""', content, re.DOTALL)
    for match in fstring_matches:
        fstr_body = match.group(1)
        if "<style>" in fstr_body or "{" in fstr_body:
            # check lines
            lines = fstr_body.split("\n")
            for idx, line in enumerate(lines):
                # if line has CSS property or selector followed by single { or }
                temp = line.replace("{{", "").replace("}}", "")
                if "{" in temp or "}" in temp:
                    # check if it is a legitimate variable expression e.g. {var}
                    tokens = re.findall(r"\{([^{}]*)\}", temp)
                    clean_line = temp
                    for tok in tokens:
                        # If token contains CSS characters like : or ; or !important, it's definitely unescaped CSS!
                        if any(c in tok for c in [":", ";", "!"]):
                            found_issues.append((p, line.strip(), tok))
                        else:
                            # It's a python variable expression
                            clean_line = clean_line.replace(f"{{{tok}}}", "")
                    if "{" in clean_line or "}" in clean_line:
                        # Bare single brace without matching close on same line
                        # Check if line looks like CSS selector e.g. .class {
                        if any(term in line for term in ["span {", "div {", "p {", "button {", ".stApp {", ".telemetry", ".kpi", ".operator", "font-weight", "color", "background", "border"]):
                            found_issues.append((p, line.strip(), "unpaired or CSS brace"))

if found_issues:
    print(f"Found {len(found_issues)} potential issues:")
    for f, l, detail in found_issues:
        print(f"  {f}: {l} -> {detail}")
else:
    print("Zero CSS f-string brace escaping issues found!")
