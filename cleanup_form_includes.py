"""
Clean up obsolete wrapper divs in form include files.
"""
import os
import re

REPORT_APP_DIR = r"d:\HRMS_Odell\templates\report_app"


def cleanup_form(content):
    """Remove obsolete wrapper divs."""
    # Remove pattern: <div class="table-header"><div><div class="row">
    # And matching closing tags

    # Match the form structure with wrappers
    # We want to keep just the form-level flex container and the field divs

    # Pattern 1: Remove `<div class="table-header">` and similar wrappers around form fields
    content = re.sub(r'\s*<div class="table-header">\s*\n', '\n', content)
    content = re.sub(r'\s*<div>\s*\n(\s*<div class="row")', r'\n\1', content)
    content = re.sub(r'\s*<div class="row">\s*\n', '\n', content)
    content = re.sub(r'\s*</div>\s*<div class="row">\s*\n', '\n', content)

    # Remove orphan </div> tags at the end before </form>
    # Multiple passes might be needed
    for _ in range(5):
        content = re.sub(
            r'(\s*</div>\s*){2,}(\s*</form>)',
            r'</form>',
            content,
        )

    # Remove obsolete `col-md-X` wrapper divs around button
    content = re.sub(
        r'<div class="col-md-\d+"[^>]*>\s*(<button[^<]*</button>)\s*</div>',
        r'<div style="display:flex; gap:8px; align-items:center;">\1</div>',
        content,
    )

    return content


# Find all form include files
INCLUDE_FILES = []
for root, dirs, files in os.walk(REPORT_APP_DIR):
    for f in files:
        if f.endswith("_admin_forms.html") or f.endswith("_admin_form.html"):
            INCLUDE_FILES.append(os.path.join(root, f))

print(f"Found {len(INCLUDE_FILES)} form include files")

for filepath in INCLUDE_FILES:
    try:
        with open(filepath, "r", encoding="utf-8") as fh:
            content = fh.read()

        # Only process files that have render_field but still have old wrappers
        if "render_field" in content and ('<div class="table-header">' in content or '<div class="row">' in content):
            new_content = cleanup_form(content)
            if new_content != content:
                with open(filepath, "w", encoding="utf-8") as fh:
                    fh.write(new_content)
                print(f"CLEANED: {filepath}")
            else:
                print(f"NO CHANGE: {filepath}")
        else:
            print(f"SKIP: {filepath}")
    except Exception as e:
        print(f"ERROR on {filepath}: {e}")
