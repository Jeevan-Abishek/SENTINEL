import re

for filepath in ["dashboard/app.py", "sentinel/dashboard/app.py"]:
    with open(filepath, "r", encoding="utf-8") as f:
        text = f.read()

    start = text.find('ECO_THEME_CSS = f"""')
    end = text.find('"""\n\nst.markdown(ECO_THEME_CSS', start)
    if end == -1:
        end = text.find('"""\n\nclean_html', start)
    if end == -1:
        end = text.find('"""\nst.markdown(ECO_THEME_CSS', start)
    
    print(f"File: {filepath}, ECO_THEME_CSS: {start} to {end}")
    eco_css = text[start:end]

    lines = eco_css.split("\n")
    for i, line in enumerate(lines):
        temp = line.replace("{{", "").replace("}}", "")
        if "{" in temp or "}" in temp:
            tokens = re.findall(r"\{[^{}]*\}", temp)
            clean_temp = temp
            for tok in tokens:
                if tok in ["{_BG_PHOTO_URI}"]:
                    clean_temp = clean_temp.replace(tok, "")
            if "{" in clean_temp or "}" in clean_temp:
                print(f"  Line {i+1} (offset in css): {line}")

print("Scan complete.")
