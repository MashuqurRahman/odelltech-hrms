function SweetDelete(e, href) {
  e.preventDefault();
  Swal.fire({
    title: 'Are you sure?',
    text: "You won't be able to revert this!",
    icon: 'warning',
    showCancelButton: true,
    confirmButtonColor: '#3085d6',
    cancelButtonColor: '#d33',
    confirmButtonText: 'Yes, delete it!'
  }).then((result) => {
    if (result.isConfirmed) {
      Swal.fire('Deleted!', 'Your file has been deleted.', 'success');
      location.href = href;
    }
  });
}

$(document).ready(function () {
  if ($("#id_mother_organization").length) {
    $("#id_mother_organization").select2();
  }
  if ($("#id_sister_organization").length) {
    $("#id_sister_organization").select2();
  }
  if ($("#id_branch").length) {
    $("#id_branch").select2();
  }

  $("#id_mother_organization").on('change', function () {
    var motherOrgId = $(this).val();
    var $sis = $("#id_sister_organization");
    var $brn = $("#id_branch");
    /* Always reset downstream dropdowns first */
    $sis.html('<option value="">--SELECT--</option>').val(null).trigger('change');
    $brn.html('<option value="">--SELECT--</option>').val(null).trigger('change');
    if (!motherOrgId) return;
    $.ajax({
      url: load_sister_organization_url,
      data: { 'mother_organization': motherOrgId },
      success: function (data) {
        $sis.html(data).val(null).trigger('change');
      }
    });
  });

  $("#id_sister_organization").on('change', function () {
    var sisOrgId = $(this).val();
    var $brn = $("#id_branch");
    $brn.html('<option value="">--SELECT--</option>').val(null).trigger('change');
    if (!sisOrgId) return;
    $.ajax({
      url: load_branch_organization_url,
      data: { 'sister_organization': sisOrgId },
      success: function (data) {
        $brn.html(data).val(null).trigger('change');
      }
    });
  });
});
