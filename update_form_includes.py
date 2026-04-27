"""
Update form include files (super_admin_forms.html, mother_admin_forms.html, etc.)
to use new theme styling with render_field and form-input classes.
"""
import os
import re

REPORT_APP_DIR = r"d:\HRMS_Odell\templates\report_app"


def transform_form_field(content):
    """Convert as_crispy_field to render_field with form-select form-input classes."""

    # Replace {{ form.X|as_crispy_field }} with field wrappers using render_field
    # Pattern: <div class="col-md-X ..."> {{ form.field|as_crispy_field }} </div>

    # First do simple replacement of as_crispy_field calls inside col-md divs
    def replace_field(match):
        full = match.group(0)
        # Extract field reference: form.X or some_form.X
        field_match = re.search(r'\{\{\s*([\w\.]+)\s*\|\s*as_crispy_field\s*\}\}', full)
        if not field_match:
            return full
        field_ref = field_match.group(1)
        # Generate a label from the field name (last part)
        field_name = field_ref.split('.')[-1].replace('_', ' ').title()

        return (
            f'<div style="min-width:200px; display:flex; flex-direction:column; gap:4px;">\n'
            f'    <label style="font-size:13px; font-weight:500; color:#374151;">{field_name}</label>\n'
            f'    {{% render_field {field_ref} class="form-select form-input" %}}\n'
            f'  </div>'
        )

    # Match wrapper divs containing as_crispy_field
    div_pattern = re.compile(
        r'<div class="col-md-\d+(?:\s+fw-bold)?[^"]*">\s*\{\{\s*[\w\.]+\s*\|\s*as_crispy_field\s*\}\}\s*</div>',
        re.DOTALL,
    )
    content = div_pattern.sub(replace_field, content)

    return content


def transform_include_file(content):
    """Apply transformations to form include files."""
    # Add widget_tweaks load if not present
    has_widget_tweaks = "widget_tweaks" in content
    if not has_widget_tweaks:
        if "{% load crispy_forms_tags %}" in content:
            content = content.replace(
                "{% load crispy_forms_tags %}",
                "{% load widget_tweaks %}",
            )
        else:
            # Add at top
            content = "{% load widget_tweaks %}\n\n" + content

    # Transform fields
    content = transform_form_field(content)

    # Update buttons cus-btn -> add-btn with proper styling
    content = re.sub(
        r'<button type="submit" class="cus-btn">Show</button>',
        '<button type="submit" class="add-btn" style="height:38px; padding:0 20px; margin-top:0 !important;">Show</button>',
        content,
    )
    content = re.sub(r'class="cus-btn"', 'class="add-btn"', content)

    # Convert form layout: replace row/col layout with flex layout
    # Main pattern: <form ...><div class="table-header"><div><div class="row">FIELDS</div></div></div></form>
    # Simplify to just have flex form
    content = re.sub(
        r'<form method="post" id="personForm"[^>]*>',
        '<form method="post" id="personForm" class="flex-grow-1" style="display:flex; flex-wrap:wrap; gap:16px; align-items:flex-end;" novalidate>',
        content,
    )

    # Remove obsolete wrapping divs - this is tricky to do cleanly in regex
    # Remove <div class="table-header"> and <div class="row"> wrappers (single-level)
    # Best to keep as is for now since the content is already in form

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

        # Skip if already updated
        if "render_field" in content and "form-select form-input" in content:
            print(f"SKIP (already updated): {filepath}")
            continue

        new_content = transform_include_file(content)

        if new_content != content:
            with open(filepath, "w", encoding="utf-8") as fh:
                fh.write(new_content)
            print(f"UPDATED: {filepath}")
        else:
            print(f"NO CHANGE: {filepath}")
    except Exception as e:
        print(f"ERROR on {filepath}: {e}")
