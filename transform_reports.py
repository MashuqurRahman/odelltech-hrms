#!/usr/bin/env python3
"""Transform all report index.html templates to new design system."""

import os
import re
from pathlib import Path

def consolidate_forms(content):
    """Replace all role-based form sections with a single consolidated form."""

    # Check what filter fields are available
    has_mother = 'form.mother_organization' in content
    has_sister = 'form.sister_organization' in content
    has_branch = 'form.branch' in content
    has_department = 'form.department' in content
    has_designation = 'form.designation' in content
    has_date = 'date_form.date' in content
    has_from_date = 'date_form.from_date' in content
    has_to_date = 'date_form.to_date' in content
    has_workplace = 'date_form.Work_place' in content or 'date_form.work_place' in content

    # Build form fields
    form_content = """<div class="table-card mb-3">
  <div class="table-header">
    <form method="post" id="reportFilterForm" class="flex-grow-1" style="display:flex; flex-wrap:wrap; gap:16px; align-items:flex-end;" novalidate>
      {% csrf_token %}
      {% if request.user.is_superuser %}
"""

    if has_mother:
        form_content += """        <div class="form-group" style="margin-bottom:0; flex:0 1 auto;">
          {{form.mother_organization|as_crispy_field}}
        </div>
"""
    if has_sister:
        form_content += """        <div class="form-group" style="margin-bottom:0; flex:0 1 auto;">
          {{form.sister_organization|as_crispy_field}}
        </div>
"""
    if has_branch:
        form_content += """        <div class="form-group" style="margin-bottom:0; flex:0 1 auto;">
          {{form.branch|as_crispy_field}}
        </div>
"""

    form_content += """      {% elif request.user.user_type == 'Mother_Organization_admin' %}
"""

    if has_sister:
        form_content += """        <div class="form-group" style="margin-bottom:0; flex:0 1 auto;">
          {{form.sister_organization|as_crispy_field}}
        </div>
"""
    if has_branch:
        form_content += """        <div class="form-group" style="margin-bottom:0; flex:0 1 auto;">
          {{form.branch|as_crispy_field}}
        </div>
"""

    form_content += """      {% elif request.user.user_type == 'Sister_Organization_admin' %}
"""

    if has_branch:
        form_content += """        <div class="form-group" style="margin-bottom:0; flex:0 1 auto;">
          {{form.branch|as_crispy_field}}
        </div>
"""

    # Add fields
    if has_department:
        form_content += """        <div class="form-group" style="margin-bottom:0; flex:0 1 auto;">
          {{form.department|as_crispy_field}}
        </div>
"""
    if has_designation:
        form_content += """        <div class="form-group" style="margin-bottom:0; flex:0 1 auto;">
          {{form.designation|as_crispy_field}}
        </div>
"""
    if has_date:
        form_content += """        <div class="form-group" style="margin-bottom:0; flex:0 1 auto;">
          {{date_form.date|as_crispy_field}}
        </div>
"""
    if has_from_date:
        form_content += """        <div class="form-group" style="margin-bottom:0; flex:0 1 auto;">
          {{date_form.from_date|as_crispy_field}}
        </div>
"""
    if has_to_date:
        form_content += """        <div class="form-group" style="margin-bottom:0; flex:0 1 auto;">
          {{date_form.to_date|as_crispy_field}}
        </div>
"""
    if has_workplace:
        form_content += """        <div class="form-group" style="margin-bottom:0; flex:0 1 auto;">
          {{date_form.Work_place|as_crispy_field}}
        </div>
"""

    form_content += """      {% endif %}
      <button type="submit" class="add-btn" style="height:38px; padding:0 20px; margin-top:0 !important;">Show</button>
    </form>
  </div>
</div>
"""

    # Remove old form sections
    content = re.sub(
        r'{% if request\.user\.is_superuser == True %}.*?{% endif %}\s*',
        '',
        content, flags=re.DOTALL
    )
    content = re.sub(
        r"{% if request\.user\.user_type == 'Mother_Organization_admin' %}.*?{% endif %}\s*",
        '',
        content, flags=re.DOTALL
    )
    content = re.sub(
        r"{% if request\.user\.user_type == 'Sister_Organization_admin' %}.*?{% endif %}\s*",
        '',
        content, flags=re.DOTALL
    )
    content = re.sub(
        r"{% if request\.user\.user_type == 'Branch'.*?{% endif %}\s*",
        '',
        content, flags=re.DOTALL
    )
    content = re.sub(
        r"{% if request\.user\.user_type == 'Regular'.*?{% endif %}\s*",
        '',
        content, flags=re.DOTALL
    )

    # Remove old contents div
    content = content.replace('<div class="contents">', '')

    # Insert new form after MainContent block
    match = re.search(r'{% block MainContent %}\s*\n', content)
    if match:
        insert_pos = match.end()
        content = content[:insert_pos] + '\n' + form_content + '\n' + content[insert_pos:]

    return content

def transform_template(content):
    """Transform a report template."""

    # Add widget_tweaks
    if '{% load crispy_forms_tags %}' in content and '{% load widget_tweaks %}' not in content:
        content = content.replace(
            '{% load crispy_forms_tags %}',
            '{% load crispy_forms_tags %}\n{% load widget_tweaks %}'
        )

    # Update Style block
    style_pattern = r'{% block Style %}.*?{% endblock Style %}'
    new_style = """{% block Style %}
<link rel='stylesheet' href='https://cdn.jsdelivr.net/npm/sweetalert2@10.10.1/dist/sweetalert2.min.css'>
<style>
  .form-input { background: #CFE3E7 !important; border-color: #CFE3E7 !important; }
  .form-input:focus { background: #fff !important; box-shadow: none !important; }
</style>
{% endblock Style %}"""

    content = re.sub(style_pattern, new_style, content, flags=re.DOTALL)

    # Consolidate forms
    content = consolidate_forms(content)

    # Replace table-area with table-card
    content = re.sub(r'<div class="table-area">', '<div class="table-card">', content)

    # Replace Font Awesome icons
    content = re.sub(r'<i class="fa fa-file-excel-o"[^>]*></i>', '<i class="bi bi-file-earmark-spreadsheet"></i>', content)
    content = re.sub(r'<i class="fa fa-print"[^>]*></i>', '<i class="bi bi-printer"></i>', content)
    content = re.sub(r'<i class="fa fa-download"[^>]*></i>', '<i class="bi bi-download"></i>', content)

    # Replace button classes
    content = re.sub(r'class="cus-btn"', 'class="add-btn"', content)

    # Update table classes
    content = re.sub(r'class="table\s+table-striped\s+table-hover"', 'class="table data-table"', content)
    content = re.sub(r'class="table\s+table-striped"', 'class="table data-table"', content)

    # Replace table-responsive
    content = re.sub(r'class="tables?\s+table-responsive"', 'class="table-responsive-lg"', content)

    return content

# List of reports to transform
reports = [
    "absent_report",
    "attendance_general_report",
    "daily_attendance_report",
    "extra_ot_payment",
    "holidays_attendance_report",
    "monthly_absent_summary_report",
    "present_report",
    "row_data",
    "summary",
    "tax_report",
    "today_present_report",
    "wages",
    "working_hour_control_report",
]

base_path = Path("D:\\HRMS_Odell\\templates\\report_app")
updated = []
errors = []

for report in reports:
    index_file = base_path / report / "index.html"
    if not index_file.exists():
        errors.append(f"NOT FOUND: {report}")
        continue

    try:
        with open(index_file, 'r', encoding='utf-8-sig') as f:
            original = f.read()

        # Skip if already updated
        if 'table-card' in original and 'add-btn' in original:
            print(f"ALREADY: {report}")
            continue

        transformed = transform_template(original)

        with open(index_file, 'w', encoding='utf-8') as f:
            f.write(transformed)

        updated.append(report)
        print(f"OK: {report}")
    except Exception as e:
        errors.append(f"ERROR {report}: {str(e)}")
        print(f"FAIL: {report}")

print(f"\nUpdated: {len(updated)}")
print(f"Errors: {len(errors)}")
if errors:
    for e in errors:
        print(f"  {e}")
