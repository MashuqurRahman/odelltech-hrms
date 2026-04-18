let benefites_form_num = 0
$('#add_benefites_id').click(
    function(event){
        event.preventDefault()
        benefites_form_num += 1      
        let cloned_node=$("#user_form").clone()   
        let formRegex = RegExp(`benefit-(\\d){1}-`,'g')
        cloned_node.html(cloned_node.html().replace(formRegex, `benefit-${benefites_form_num}-`))
        cloned_node.appendTo("#biometric_table")        
        $('#biometric_table #id_biometric-TOTAL_FORMS').attr('value', `${benefites_form_num+1}`)
        // console.log($('#biometric_table #id_form-TOTAL_FORMS').attr('value'))
    }
  )
  
//   $("#id_branch").change(function () {
//       var branchId = $(this).val();  
//       $.ajax({                       
//         url: load_attendance_device_url,
//         data: {
//           'branch': branchId   
//         },
//         success: function (data) { 
//           for(i=0; i<=biometric_form_num; i++){
//           $(`#id_biometric-${i}-device`).html(data);  
//           }
//         }
//       }); 
//     });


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
  
    $(document).ready(function() {
    $("#id_shift_name").select2({
    });
  });
  $(document).ready(function() {
    $("#id_leave_approver").select2({
    });
  });
  $(document).ready(function() {
    $("#id_working_place").select2({
    });
  });
  $(document).ready(function() {
    $("#id_over_time").select2({
    });
  });
  $(document).ready(function() {
    $("#id_grade").select2({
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
      $("#id_department").html(data);  
      }
  }); 
});

$("#id_branch").change(function () {
  var branchId = $(this).val();  
  $.ajax({                       
    url: load_shift_name_url,
    
    data: {
      'branch': branchId   
    },
    success: function (data) { 
      $("#id_shift_name").html(data);  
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

$(document).ready(function() {
  $("#id_shift_name").select2({
  });
});




  
  $("#id_department").change(function () {
    var departmentId = $(this).val(); 
    console.log($(this).val())
    $.ajax({                       
      url: dept_url,                    
      data: {
        'departmentID': departmentId       
      },
      
      success: function (data) { 
        console.log(data)
        $("#id_designation").html(data);  
      }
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
    $("#id_benefit_type").select2({
        
    });
  });
  
  
/*$('#id_present_division').select2()*/



