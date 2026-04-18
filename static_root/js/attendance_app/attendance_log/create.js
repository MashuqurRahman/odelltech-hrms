

function SweetDelete(e,href){
    e.preventDefault()
    var self = $(this)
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
        Swal.fire(
          'Deleted!',
          'Your file has been deleted.',
          'success',
          
        )
        location.href = href
    
      }
    })
  }
  
  
  
  $("#searchInput").keyup(function () {
    
  if($(this).val())
    
    $.ajax({                       
    url: ajax_search_url,                   
    data: {
      'user_name': $(this).val()       
    },
    success: function (data) {   
      $("#usertList").html(data);  
    }
  });
  else
  location.href = redirect_url
  
  
  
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
          console.log(data);
          $("#id_branch").html(data);  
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
        $("#id_department").html(data);  
        }
    }); 
  });

  $("#id_department").change(function () {
    var departmentId  = $(this).val();  
    console.log(departmentId)
    $.ajax({                       
      url: load_emp,
      data: {
        'departmentID': departmentId   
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
      url: load_attendance_device_url,
      data: {
        'branch': branchId   
      },
      success: function (data) { 
    
        $('#id_device_id').html(data);  
        
      }
    }); 
  });
  
  
  $(document).ready(function() {
    $("#id_device_id").select2({ 
    });
  });

  $(document).ready(function() {
    $("#id_sister_organization").select2({ 
    });
  });
  
  
  $(document).ready(function() {
    $("#id_branch").select2({
        
    });
  });
  
  
  
  $(document).ready(function() {
    $("#id_mother_organization").select2({
        
    });
  });
  
  
$(document).ready(function() {
    $("#id_employee").select2({
        
    });
  });
  
  $(document).ready(function() {
    $("#id_designation").select2({
        
    });
  });

  $(document).ready(function() {
    $("#id_department").select2({
        
    });
  });
  $(document).ready(function() {
    $("#id_year").select2({
        
    });
  });
  $(document).ready(function() {
    $("#id_month").select2({
        
    });
  });
  $(document).ready(function() {
    $("#id_on_which_penalty_permanent").select2({
        
    });
  });
  
  $(document).ready(function() {
    $("#id_on_which_penalty_provision").select2({
        
    });
  });

  $(document).ready(function() {
    $("#id_deduction_process").select2({
        
    });
  });

  $(document).ready(function() {
    $("#id_log_type").select2({ 
    });
  });



  // $('#id_out_time').attr("type","datetime-local");
  // $('#over_time_boundary').attr("type","datetime-local");