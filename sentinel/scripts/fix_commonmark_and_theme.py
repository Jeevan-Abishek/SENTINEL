import re
from pathlib import Path

print("=== APPLYING COMMONMARK INDENTATION & TRANSLUCENCY FIXES ===")

# 1. Update dashboard/components/theme.py and sentinel/dashboard/components/theme.py
theme_file = Path("dashboard/components/theme.py")
theme_code = theme_file.read_text(encoding="utf-8")

# Ensure --card-bg is translucent frosted glass (0.85) so the crowd photo shows through
theme_code = re.sub(
    r"--card-bg:\s*rgba\(255,\s*255,\s*255,\s*0\.\d+\);",
    "--card-bg: rgba(255, 255, 255, 0.85);",
    theme_code
)
# Ensure ::after is soft ambient 0.10-0.25 rather than heavy veil
theme_code = re.sub(
    r"rgba\(248,\s*250,\s*252,\s*0\.\d+\)",
    "rgba(248, 250, 252, 0.10)",
    theme_code
)
theme_code = re.sub(
    r"rgba\(241,\s*245,\s*249,\s*0\.\d+\)",
    "rgba(241, 245, 249, 0.25)",
    theme_code
)

for p in [Path("dashboard/components/theme.py"), Path("sentinel/dashboard/components/theme.py")]:
    p.write_text(theme_code, encoding="utf-8")
    print(f"Updated theme: {p}")

# 2. Update dashboard/components/map.py and sentinel/dashboard/components/map.py
for p in [Path("dashboard/components/map.py"), Path("sentinel/dashboard/components/map.py")]:
    content = p.read_text(encoding="utf-8")
    if "def clean_html(" not in content:
        helper = '''import re

def clean_html(html_str: str) -> str:
    if not html_str:
        return ""
    s = re.sub(r"<!--.*?-->", "", html_str, flags=re.DOTALL)
    return "\\n".join(line.strip() for line in s.splitlines() if line.strip())
'''
        content = helper + "\n" + content
    
    # Wrap return in clean_html
    if 'return clean_html(f"""' not in content and 'return f"""' in content:
        content = content.replace('    return f"""\n    <div class="saas-card"', '    raw_html = f"""\n<div class="saas-card"')
        content = content.replace('    </div>\n    """', '</div>\n"""\n    return clean_html(raw_html)')

    p.write_text(content, encoding="utf-8")
    print(f"Updated map: {p}")

# 3. Patch dashboard/pages/digital_map.py and sentinel/dashboard/pages/digital_map.py
for p in [Path("dashboard/pages/digital_map.py"), Path("sentinel/dashboard/pages/digital_map.py")]:
    content = p.read_text(encoding="utf-8")
    
    if "def clean_html(" not in content:
        import_helper = '''
import re

def clean_html(html_str: str) -> str:
    if not html_str:
        return ""
    s = re.sub(r"<!--.*?-->", "", html_str, flags=re.DOTALL)
    return "\\n".join(line.strip() for line in s.splitlines() if line.strip())
'''
        content = content.replace("from typing import Dict, Any, List, Optional, Tuple",
                                  "from typing import Dict, Any, List, Optional, Tuple" + import_helper)

    # Wrap st.markdown calls with clean_html
    # Case 1: with filt_col2: st.markdown(f"""...""", unsafe_allow_html=True)
    content = re.sub(
        r'with filt_col2:\s*st\.markdown\(\s*f?"""(.*?)"""\s*,\s*unsafe_allow_html=True\s*\)',
        r'with filt_col2:\n        st.markdown(clean_html(f"""\1"""), unsafe_allow_html=True)',
        content,
        flags=re.DOTALL
    )
    # Case 2: Quick Live Telemetry Strip under Map
    content = re.sub(
        r'# Quick Live Telemetry Strip under Map\s*st\.markdown\(\s*f?"""(.*?)"""\s*,\s*unsafe_allow_html=True\s*\)',
        r'# Quick Live Telemetry Strip under Map\n        st.markdown(clean_html(f"""\1"""), unsafe_allow_html=True)',
        content,
        flags=re.DOTALL
    )
    # Case 3: Live Calibrated Zones Summary list items
    content = re.sub(
        r'st\.markdown\(\s*f?"""\s*(<div style="border-left:\s*3px solid {border_c};.*?</div>)\s*"""\s*,\s*unsafe_allow_html=True\s*\)',
        r'st.markdown(clean_html(f"""\1"""), unsafe_allow_html=True)',
        content,
        flags=re.DOTALL
    )

    p.write_text(content, encoding="utf-8")
    print(f"Updated digital_map: {p}")

# 4. Patch dashboard/pages/zone_management.py and sentinel/dashboard/pages/zone_management.py
for p in [Path("dashboard/pages/zone_management.py"), Path("sentinel/dashboard/pages/zone_management.py")]:
    content = p.read_text(encoding="utf-8")
    
    if "def clean_html(" not in content:
        import_helper = '''
import re

def clean_html(html_str: str) -> str:
    if not html_str:
        return ""
    s = re.sub(r"<!--.*?-->", "", html_str, flags=re.DOTALL)
    return "\\n".join(line.strip() for line in s.splitlines() if line.strip())
'''
        content = content.replace("from typing import Dict, Any, List, Optional, Tuple",
                                  "from typing import Dict, Any, List, Optional, Tuple" + import_helper)

    # Wrap kpi cards and density preview in clean_html
    content = re.sub(
        r'st\.markdown\(\s*f?"""\s*(<div class="kpi-card">.*?</div>)\s*"""\s*,\s*unsafe_allow_html=True\s*\)',
        r'st.markdown(clean_html(f"""\1"""), unsafe_allow_html=True)',
        content,
        flags=re.DOTALL
    )
    content = re.sub(
        r'st\.markdown\(\s*f?"""\s*(<div style="background:\s*rgba\(255,\s*255,\s*255,\s*0\.92\);.*?</div>)\s*"""\s*,\s*unsafe_allow_html=True\s*\)',
        r'st.markdown(clean_html(f"""\1"""), unsafe_allow_html=True)',
        content,
        flags=re.DOTALL
    )
    content = re.sub(
        r'st\.markdown\(\s*f?"""\s*(<div style="border-left:\s*4px solid {meta\[\'color\'\]};.*?</div>)\s*"""\s*,\s*unsafe_allow_html=True\s*\)',
        r'st.markdown(clean_html(f"""\1"""), unsafe_allow_html=True)',
        content,
        flags=re.DOTALL
    )

    p.write_text(content, encoding="utf-8")
    print(f"Updated zone_management: {p}")

print("=== FIXES COMPLETED SUCCESSFULLY ===")
