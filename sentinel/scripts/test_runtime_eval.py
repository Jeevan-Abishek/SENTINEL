import sys
from pathlib import Path

# Add workspace to sys.path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent.parent))

# Test executing dashboard/app.py up to line 1020
with open("dashboard/app.py", "r", encoding="utf-8") as f:
    lines = f.readlines()

print(f"Total lines: {len(lines)}")
# Let's inspect line 755
for i in range(740, 770):
    print(f"{i+1}: {lines[i]}", end="")

code_snippet = "".join(lines[:1020])
global_dict = {"__file__": str(Path("dashboard/app.py").resolve()), "__name__": "__main__"}
try:
    exec(code_snippet, global_dict)
    print("\n✓ Top of dashboard/app.py executed cleanly!")
except Exception as e:
    print(f"\n✗ Runtime Exception: {type(e).__name__}: {e}")
    import traceback
    traceback.print_exc()
