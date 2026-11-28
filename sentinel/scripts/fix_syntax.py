import py_compile
import re
import sys

def fix_file(filepath):
    with open(filepath, 'r', encoding='utf-8') as f:
        content = f.read()

    # The 4 erroneous replacements had:
    # </div>\n            """),\n            unsafe_allow_html=True,
    # where the st.markdown was NOT preceded by clean_html(

    # Let's inspect each occurrence of """), in the file:
    lines = content.split('\n')
    new_lines = []
    
    # We can track whether an open clean_html( was seen
    for i, line in enumerate(lines):
        if '            """),' in line:
            # Check backwards to see if clean_html( was on the opening st.markdown
            # search up to 40 lines above
            found_clean = False
            for j in range(max(0, i - 40), i):
                if 'clean_html(' in lines[j]:
                    found_clean = True
                    break
                if 'st.markdown(' in lines[j] or 'st.sidebar.markdown(' in lines[j]:
                    found_clean = False
                    # keep checking if earlier in statement
            if not found_clean:
                # replace with """
                line = line.replace('            """),', '            """,')
        new_lines.append(line)

    fixed_content = '\n'.join(new_lines)

    with open(filepath, 'w', encoding='utf-8') as f:
        f.write(fixed_content)

    print(f"Checking compilation for {filepath}...")
    try:
        py_compile.compile(filepath, doraise=True)
        print(f"SUCCESS: {filepath} compiles cleanly!")
    except Exception as e:
        print(f"ERROR: {e}")

if __name__ == '__main__':
    fix_file('dashboard/app.py')
    fix_file('sentinel/dashboard/app.py')
