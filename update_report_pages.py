"""
Batch-update report_app pages to new index template theme.
Apply common transformations:
- Replace contents/table-area/table-title structure with table-card/table-header
- Update CSS to include full Select2 styling
- Update buttons cus-btn -> add-btn
- Update Font Awesome -> Bootstrap Icons
- Update tables to data-table style
- Update form includes to use render_field with form-input classes
"""
import os
import re

REPORT_APP_DIR = r"d:\HRMS_Odell\templates\report_app"

# Standard CSS block for index pages
STANDARD_CSS = """{% block Style %}
<style>
  .form-input { background: #CFE3E7 !important; border-color: #CFE3E7 !important; color: #374151 !important; }
  .form-input:focus { background: #fff !important; box-shadow: none !important; border-color: #CFE3E7 !important; }
  .form-select.form-input {
    background-color: #CFE3E7 !important;
    background-image: url("data:image/svg+xml,%3csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 16 16'%3e%3cpath fill='none' stroke='%23343a40' stroke-linecap='round' stroke-linejoin='round' stroke-width='2' d='M2 5l6 6 6-6'/%3e%3c/svg%3e") !important;
    background-repeat: no-repeat !important;
    background-position: right 0.75rem center !important;
    background-size: 16px 12px !important;
    border-color: #CFE3E7 !important;
    padding-right: 2.5rem !important;
  }
  .form-select.form-input:focus { background-color: #fff !important; border-color: #CFE3E7 !important; }
  input.form-control.form-input { background-color: #CFE3E7 !important; border-color: #CFE3E7 !important; }
  input.form-control.form-input:focus { background-color: #fff !important; border-color: #CFE3E7 !important; }
  .select2-container--default .select2-selection--single {
    background-color: #CFE3E7 !important;
    border: 1px solid #CFE3E7 !important;
    border-radius: 0.375rem !important;
    height: 38px !important;
    padding: 0.375rem 0.75rem !important;
    display: flex !important;
    align-items: center !important;
  }
  .select2-container--default .select2-selection--single .select2-selection__rendered {
    color: #374151 !important;
    padding: 0 !important;
    line-height: 1.5 !important;
  }
  .select2-container--default .select2-selection--single .select2-selection__arrow { display: none !important; }
  .select2-container--default .select2-selection--single:focus { background-color: #fff !important; border-color: #CFE3E7 !important; box-shadow: none !important; }
  .select2-container--open .select2-selection--single { background-color: #fff !important; border-color: #CFE3E7 !important; }
  .right { text-align: right !important; }
</style>
{% endblock Style %}"""


def transform_index_file(content, page_title="Report"):
    """Apply basic transformations to an index file."""
    original = content

    # 1. Add widget_tweaks if not present
    if "{% load widget_tweaks %}" not in content:
        content = content.replace("{% load static %}", "{% load static %}\n{% load widget_tweaks %}")

    # 2. Replace block Style block (replace whole block with standard CSS)
    style_pattern = re.compile(
        r"\{% block Style %\}.*?\{% endblock Style %\}",
        re.DOTALL,
    )
    if style_pattern.search(content):
        content = style_pattern.sub(STANDARD_CSS, content, count=1)
    elif "{% block title %}" in content:
        # Add Style block after title
        content = re.sub(
            r"(\{% endblock title %\})",
            r"\1\n\n" + STANDARD_CSS,
            content,
            count=1,
        )

    # 3. Add PageBackBtn and PageHeader if not present
    if "PageBackBtn" not in content:
        # Add after Style block
        page_header_block = (
            f"\n{{% block PageBackBtn %}}<button class=\"back-btn\" onclick=\"history.back()\">"
            f"<i class=\"bi bi-chevron-left\"></i></button>{{% endblock %}}\n"
            f"{{% block PageHeader %}}{page_title}{{% endblock %}}\n"
        )
        content = content.replace(
            "{% endblock Style %}",
            "{% endblock Style %}" + page_header_block,
            1,
        )

    # 4. Remove old structure: <div class="contents">
    content = re.sub(r'\s*<div class="contents">\s*', '\n', content)

    # 5. Replace <div class="table-area"> with <div class="table-card">
    content = re.sub(r'<div class="table-area">', '<div class="table-card">', content)

    # 6. Remove table-title section pattern
    table_title_pattern = re.compile(
        r'<div class="table-title">\s*<div class="row">\s*<div class="col-md-\d+">\s*'
        r'<div class="[^"]*">\s*<h\d>[^<]*</h\d>\s*</div>\s*</div>\s*</div>\s*</div>',
        re.DOTALL,
    )
    content = table_title_pattern.sub('', content)

    # 7. Update buttons: cus-btn -> add-btn
    content = re.sub(r'class="cus-btn"', 'class="add-btn"', content)

    # 8. Update Font Awesome icons to Bootstrap Icons
    fa_to_bi = {
        r'<i class="fa fa-pencil"[^>]*></i>': '<i class="bi bi-pencil"></i>',
        r'<i class="fa fa-trash"[^>]*></i>': '<i class="bi bi-trash"></i>',
        r'<i class="fa fa-eye"[^>]*></i>': '<i class="bi bi-eye"></i>',
        r'<i class="fa fa-print"[^>]*></i>': '<i class="bi bi-printer"></i>',
        r'<i class="fa fa-plus-circle"[^>]*></i>': '<i class="bi bi-plus-lg"></i>',
        r'<i class="fa fa-file-excel-o"[^>]*></i>': '<i class="bi bi-file-earmark-excel"></i>',
        r'<i class="fa fa-search"[^>]*></i>': '<i class="bi bi-search"></i>',
    }
    for pattern, replacement in fa_to_bi.items():
        content = re.sub(pattern, replacement, content)

    # 9. Update tables: table-striped table-hover -> data-table
    content = re.sub(
        r'<table([^>]*)class="table\s+(?:\s*table-striped\s*|\s*table-hover\s*)+([^"]*)"',
        r'<table\1class="table data-table\2"',
        content,
    )

    # 10. Update tables responsive wrappers
    content = re.sub(
        r'<div class="tables table-responsive"',
        r'<div class="table-responsive-lg"',
        content,
    )

    # 11. Update ul.action lists pattern - convert to action-link style
    # Simple pattern: <ul class="action"><li><a ...><i class="bi bi-pencil"></i></a></li></ul>
    # Replace `<ul class="action">` with empty container and `<li>` with empty
    content = re.sub(r'<ul class="action">', '', content)
    content = re.sub(r'</ul>', '', content)
    content = re.sub(r'<li>\s*(<a[^>]*?>)', r'\1', content)
    content = re.sub(r'(</a>)\s*</li>', r'\1', content)

    return content


def get_page_title_from_filename(filepath):
    """Generate a page title from the filepath."""
    rel = os.path.relpath(filepath, REPORT_APP_DIR)
    parts = os.path.splitext(rel)[0].split(os.sep)
    # Use folder name as title
    folder = parts[-2] if len(parts) > 1 else parts[0]
    title = folder.replace("_", " ").replace("-", " ").title()
    return title


# Find all index files
INDEX_FILES = []
for root, dirs, files in os.walk(REPORT_APP_DIR):
    for f in files:
        if f == "index.html" or f.endswith("_index.html"):
            INDEX_FILES.append(os.path.join(root, f))

print(f"Found {len(INDEX_FILES)} index files")

# Process each file
for filepath in INDEX_FILES:
    try:
        with open(filepath, "r", encoding="utf-8") as fh:
            content = fh.read()

        # Skip files that already have new structure
        if "PageHeader" in content and "table-card" in content and "table-area" not in content:
            print(f"SKIP (already updated): {filepath}")
            continue

        title = get_page_title_from_filename(filepath)
        new_content = transform_index_file(content, title)

        if new_content != content:
            with open(filepath, "w", encoding="utf-8") as fh:
                fh.write(new_content)
            print(f"UPDATED: {filepath}")
        else:
            print(f"NO CHANGE: {filepath}")
    except Exception as e:
        print(f"ERROR on {filepath}: {e}")
