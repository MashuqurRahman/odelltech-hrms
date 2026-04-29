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
      if(mother_organizationId) {
        $.ajax({
          url: load_sister_organization_url,
          type: 'GET',
          data: {
            'mother_organization': mother_organizationId
          },
          success: function (data) {
            try {
              $("#id_sister_organization").select2('destroy');
            } catch(e) {}
            $("#id_sister_organization").html(data);
            $("#id_sister_organization").select2({});
          },
          error: function() {
            console.log('Error loading sister organizations');
          }
        });
      }
  });



  $("#id_sister_organization").change(function () {
      var sister_organizationId = $(this).val();
      if(sister_organizationId) {
        $.ajax({
          url: load_branch_organization_url,
          type: 'GET',
          data: {
            'sister_organization': sister_organizationId
          },
          success: function (data) {
            try {
              $("#id_branch").select2('destroy');
            } catch(e) {}
            $("#id_branch").html(data);
            $("#id_branch").select2({});
          },
          error: function() {
            console.log('Error loading branches');
          }
        });
      }
  });


  $("#id_branch").change(function () {
    var branchId = $(this).val();
    if(branchId) {
      $.ajax({
        url: load_department_url,
        type: 'GET',
        data: {
          'branch': branchId
        },
        success: function (data) {
          console.log(data);
          try {
            $("#id_department").select2('destroy');
          } catch(e) {}
          $("#id_department").html(data);
          $("#id_department").select2({});
        },
        error: function() {
          console.log('Error loading departments');
        }
      });
    }
  });

  $("#id_department").change(function () {
    var departmentId = $(this).val();
    if(departmentId) {
      $.ajax({
        url: load_designation_url,
        type: 'GET',
        data: {
          'department': departmentId
        },
        success: function (data) {
          console.log(data);
          try {
            $("#id_designation").select2('destroy');
          } catch(e) {}
          $("#id_designation").html(data);
          $("#id_designation").select2({});
        },
        error: function() {
          console.log('Error loading designations');
        }
      });
    }
  });

  $("#id_designation").change(function () {
    var designationtId = $(this).val();
    if(designationtId) {
      $.ajax({
        url: load_employee_url,
        type: 'GET',
        data: {
          'designationId': designationtId
        },
        success: function (data) {
          try {
            $("#id_employee").select2('destroy');
          } catch(e) {}
          $("#id_employee").html(data);
          $("#id_employee").select2({});
        },
        error: function() {
          console.log('Error loading employees');
        }
      });
    }
  });
  
  
  
  
  $(document).ready(function() {
    $("#id_mother_organization").select2({
        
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
    $("#id_department").select2({
        
    });
  });

  $(document).ready(function() {
    $("#id_designation").select2({
        
    });
  });

  $(document).ready(function() {
    $("#id_employee").select2({
        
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
  

  
  

  $('#employee-payroll-salary-report-pdf-button').click(function() {
    console.log('Clicked pdf');
    $('#employee-payroll-salary-report-table-pdf').print();
    
    return false;
});
  

