import os
from pathlib import Path

dirs_to_check = [
    Path("dashboard/pages"),
    Path("sentinel/dashboard/pages"),
    Path("dashboard/components"),
    Path("sentinel/dashboard/components"),
    Path("dashboard"),
    Path("sentinel/dashboard"),
]

for d in dirs_to_check:
    for p in d.glob("*.py"):
        content = p.read_text(encoding="utf-8")
        orig = content
        # replace use_container_width=True with width="stretch" or width='stretch'
        content = content.replace("use_container_width=True", "width='stretch'")
        content = content.replace("use_column_width=True", "width='stretch'")
        if content != orig:
            p.write_text(content, encoding="utf-8")
            print(f"Updated deprecations in {p}")

print("Done scanning and replacing deprecations.")
