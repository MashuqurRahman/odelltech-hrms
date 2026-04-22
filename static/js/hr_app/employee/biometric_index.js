$(document).ready(function() {
  initSelect2();

  // Check if there are results from a previous submission
  var hasResults = $('#hasResults').val() === 'true';

  // If no results, reset form and clear the results table
  if (!hasResults) {
    resetForm();
    clearAllResultsTable();
  }
});

function clearAllResultsTable() {
  // Force clear all results tables - show "No data found"
  var resultsTables = $('div.table-responsive-lg table tbody');
  if (resultsTables.length > 0) {
    resultsTables.each(function() {
      var colspanCount = $(this).closest('table').find('thead th').length;
      $(this).html('<tr><td colspan="' + colspanCount + '" class="text-center py-4 text-muted">No data found</td></tr>');
    });
  }
}

function resetForm() {
  // Reset all select elements to empty
  $("#id_mother_organization").val('').prop('selected', true);
  $("#id_sister_organization").val('').prop('selected', true);
  $("#id_branch").val('').prop('selected', true);
  $("#id_department").val('').prop('selected', true);
  $("#id_designation").val('').prop('selected', true);
  $("#id_employee").val('').prop('selected', true);

  // Reset form itself
  document.getElementById('personForm').reset();
}

function initSelect2() {
  var select2Config = {
    width: '100%',
    allowClear: false
  };

  $("#id_mother_organization").select2(select2Config);
  $("#id_sister_organization").select2(select2Config);
  $("#id_branch").select2(select2Config);
  $("#id_department").select2(select2Config);
  $("#id_designation").select2(select2Config);
  $("#id_employee").select2(select2Config);
}

$("#id_mother_organization").change(function () {
  var mother_organizationId = $(this).val();
  $.ajax({
    url: load_sister_organization_url,
    data: {
      'mother_organization': mother_organizationId
    },
    success: function (data) {
      console.log(data);
      $("#id_sister_organization").select2('destroy').html(data).select2({width: '100%'});
      $("#id_branch").select2('destroy').html('<option value="">--SELECT--</option>').select2({width: '100%'});
      $("#id_department").select2('destroy').html('<option value="">--SELECT--</option>').select2({width: '100%'});
      $("#id_designation").select2('destroy').html('<option value="">--SELECT--</option>').select2({width: '100%'});
      $("#id_employee").select2('destroy').html('<option value="">--SELECT--</option>').select2({width: '100%'});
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
      $("#id_branch").select2('destroy').html(data).select2({width: '100%'});
      $("#id_department").select2('destroy').html('<option value="">--SELECT--</option>').select2({width: '100%'});
      $("#id_designation").select2('destroy').html('<option value="">--SELECT--</option>').select2({width: '100%'});
      $("#id_employee").select2('destroy').html('<option value="">--SELECT--</option>').select2({width: '100%'});
    }
  });
});

$("#id_branch").change(function () {
  var branchId = $(this).val();
  $.ajax({
    url: load_department_url,
    data: {
      'branch': branchId
    },
    success: function (data) {
      console.log(data);
      $("#id_department").select2('destroy').html(data).select2({width: '100%'});
      $("#id_designation").select2('destroy').html('<option value="">--SELECT--</option>').select2({width: '100%'});
      $("#id_employee").select2('destroy').html('<option value="">--SELECT--</option>').select2({width: '100%'});
    }
  });
});

$("#id_department").change(function () {
  var departmentId = $(this).val();
  $.ajax({
    url: load_designation_url,
    data: {
      'department': departmentId
    },
    success: function (data) {
      console.log(data);
      $("#id_designation").select2('destroy').html(data).select2({width: '100%'});
      $("#id_employee").select2('destroy').html('<option value="">--SELECT--</option>').select2({width: '100%'});
    }
  });
});

$("#id_designation").change(function () {
  var designationId = $(this).val();
  $.ajax({
    url: load_employee_url,
    data: {
      'designation': designationId
    },
    success: function (data) {
      console.log(data);
      $("#id_employee").select2('destroy').html(data).select2({width: '100%'});
    }
  });
});

// Form validation on submit
$("#personForm").on('submit', function(e) {
  // Check if employee field has a value
  var employeeValue = $("#id_employee").val();

  if (!employeeValue || employeeValue === '') {
    e.preventDefault();
    Swal.fire({
      title: 'Selection Required',
      text: 'Please select an Employee before clicking Show',
      icon: 'warning',
      confirmButtonColor: '#3085d6',
      confirmButtonText: 'OK'
    });
    return false;
  }

  // Mark that form was submitted, so results should be preserved
  $(this).data('submitted', true);
});
