$(document).ready(function() {
  $("#id_mother_organization").select2();
  $("#id_sister_organization").select2();
  $("#id_branch").select2();
});

$("#id_mother_organization").change(function () {
  var mother_organizationId = $(this).val();
  $.ajax({
    url: load_sister_organization_url,
    data: {
      'mother_organization': mother_organizationId
    },
    success: function (data) {
      console.log(data);
      $("#id_sister_organization").select2('destroy').html(data).select2();
      $("#id_branch").select2('destroy').html('<option value="">--SELECT--</option>').select2();
    }
  });
});

$("#id_sister_organization").change(function () {
  var sister_organizationId = $(this).val();
  $.ajax({
    url: load_branch_organization_url,
    data: {
      'sister_organization': sister_organizationId
    },
    success: function (data) {
      console.log(data);
      $("#id_branch").select2('destroy').html(data).select2();
    }
  });
});
