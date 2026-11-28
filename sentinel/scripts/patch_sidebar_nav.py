from pathlib import Path

# 1. Update dashboard/components/theme.py and sentinel/dashboard/components/theme.py
for p in [Path("dashboard/components/theme.py"), Path("sentinel/dashboard/components/theme.py")]:
    content = p.read_text(encoding="utf-8")
    if '[data-testid="stSidebarNav"]' not in content:
        sidebar_rule = '''
    /* Hide Streamlit default multi-page file list navigation */
    [data-testid="stSidebarNav"],
    div[data-testid="stSidebarNav"],
    ul[data-testid="stSidebarNavItems"] {
        display: none !important;
        height: 0px !important;
        overflow: hidden !important;
        margin: 0 !important;
        padding: 0 !important;
    }
'''
        content = content.replace('section[data-testid="stSidebar"],', sidebar_rule + '\n    section[data-testid="stSidebar"],')
        p.write_text(content, encoding="utf-8")
        print(f"Added stSidebarNav hide rule to {p}")

# 2. Update dashboard/app.py and sentinel/dashboard/app.py
for p in [Path("dashboard/app.py"), Path("sentinel/dashboard/app.py")]:
    content = p.read_text(encoding="utf-8")
    if '[data-testid="stSidebarNav"]' not in content:
        app_rule = '''
/* Hide Streamlit default multi-page file list navigation */
[data-testid="stSidebarNav"],
div[data-testid="stSidebarNav"],
ul[data-testid="stSidebarNavItems"] {{
    display: none !important;
    height: 0px !important;
    overflow: hidden !important;
    margin: 0 !important;
    padding: 0 !important;
}}
'''
        content = content.replace('/* 3. Dedicated Shaded Tactical Sidebar with Daylight Command Console Styling */',
                                  app_rule + '\n/* 3. Dedicated Shaded Tactical Sidebar with Daylight Command Console Styling */')
        p.write_text(content, encoding="utf-8")
        print(f"Added stSidebarNav hide rule to {p}")

print("Done updating CSS for stSidebarNav.")
