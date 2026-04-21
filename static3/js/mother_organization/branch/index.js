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

  $("#id_mother_organization").on('change', function () {
    var motherOrgId = $(this).val();
    var $sis = $("#id_sister_organization");

    /* Destroy Select2, reset options, reinit so dropdown reflects new options */
    $sis.select2('destroy')
        .html('<option value="">--SELECT--</option>');

    if (!motherOrgId) {
      $sis.select2();
      return;
    }

    $.ajax({
      url: load_sister_organization_url,
      data: { 'mother_organization': motherOrgId },
      success: function (data) {
        $sis.html(data).select2();
      }
    });
  });
});
