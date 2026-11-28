import py_compile
import ast
import traceback
from pathlib import Path

files_to_check = [
    Path("dashboard/app.py"),
    Path("sentinel/dashboard/app.py"),
] + list(Path("dashboard/pages").glob("*.py")) + list(Path("sentinel/dashboard/pages").glob("*.py"))

print(f"Auditing {len(files_to_check)} files...")

errors = []
for p in files_to_check:
    try:
        py_compile.compile(str(p), doraise=True)
        # Also parse AST
        ast.parse(p.read_text(encoding="utf-8"))
        print(f"  ✓ {p} compiles cleanly")
    except Exception as e:
        print(f"  ✗ {p}: {type(e).__name__}: {e}")
        errors.append((str(p), str(e)))

if errors:
    print(f"\nTotal Errors: {len(errors)}")
    for f, err in errors:
        print(f"  - {f}: {err}")
else:
    print("\nAll files compiled and parsed successfully!")
