
  
  $("#id_mother_organization").change(function () { 
    var mother_organizationId = $(this).val();  
    $.ajax({                       
    url: load_sister_organization_url,
    
    data: {
        'mother_organization': mother_organizationId   
    },
    success: function (data) { 
        $("#id_sister_organization").html(data);  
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
        $("#id_branch").html(data);  
        }
    }); 
});

$("#id_branch").change(function () {
  var branchId = $(this).val();  
  $.ajax({                       
    url: load_emp,
    
    data: {
      'branch': branchId   
    },
    success: function (data) { 
      console.log(data);
      $("#id_employee").html(data);  
      }
  }); 
});
$("#id_branch").change(function () {
  var branchId = $(this).val();  
  $.ajax({                       
    url: load_emp,
    
    data: {
      'branch': branchId   
    },
    success: function (data) { 
      console.log(data);
      $("#id_work_handover").html(data);  
      }
  }); 
});

$(document).ready(function() {
  $("#id_mother_organization").select2({
      
  });
});
$(document).ready(function() {
  $("#id_work_handover").select2({
      
  });
});

$(document).ready(function() {
  $("#id_sister_organization").select2({
      
  });
});

$(document).ready(function() {
  $("#id_employee").select2({
      
  });
});
$(document).ready(function() {
  $("#id_branch").select2({
      
  });
});


$(document).ready(function() {
  $("#id_department").select2({
      
  });
});
$(document).ready(function() {
  $("#id_designation").select2({
      
  });
});
$(document).ready(function() {
  $("#id_leave_type").select2({
      
  });
});
$(document).ready(function() {
  $("#id_year").select2({
      
  });
});

$("#id_from_date").attr("type", "date");
$("#id_to_date").attr("type", "date");