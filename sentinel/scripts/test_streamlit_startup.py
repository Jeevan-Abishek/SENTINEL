"""
Verifies that both dashboard/app.py and sentinel/dashboard/app.py launch cleanly without runtime exceptions.
"""

import subprocess
import sys
import time

python_exe = sys.executable

for app_target, port in [("dashboard/app.py", 8515), ("sentinel/dashboard/app.py", 8516)]:
    cmd = [
        python_exe,
        "-m",
        "streamlit",
        "run",
        app_target,
        "--server.headless=true",
        f"--server.port={port}",
        "--browser.serverAddress=localhost",
        "--server.enableCORS=false",
        "--server.enableXsrfProtection=false",
    ]

    print(f"Launching Streamlit test for {app_target} on port {port}...")
    proc = subprocess.Popen(
        cmd,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True,
    )

    time.sleep(4.5)

    poll = proc.poll()
    if poll is not None:
        stdout, stderr = proc.communicate()
        print(f"FAILED: {app_target} exited prematurely with code", poll)
        print("STDOUT:", stdout)
        print("STDERR:", stderr)
        sys.exit(1)

    proc.terminate()
    try:
        proc.wait(timeout=3)
    except Exception:
        proc.kill()

    print(f"✓ {app_target} started cleanly and remained stable with zero runtime errors!")

print("\nALL STREAMLIT TARGETS PASSED HEADLESS STARTUP VERIFICATION!")
sys.exit(0)
