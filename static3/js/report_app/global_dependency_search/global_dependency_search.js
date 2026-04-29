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
  
  
  
  
  
  $(document).on('change', "#id_mother_organization", function () {
      var mother_organizationId = $(this).val();
      console.log('Mother org changed to:', mother_organizationId);
      if(mother_organizationId) {
        console.log('Loading sister organizations from:', load_sister_organization_url);
        $.ajax({
          url: load_sister_organization_url,
          type: 'GET',
          data: {
            'mother_organization': mother_organizationId
          },
          success: function (data) {
            console.log('Sister organizations loaded:', data);
            try {
              $("#id_sister_organization").select2('destroy');
            } catch(e) {
              console.log('Select2 destroy error:', e);
            }
            $("#id_sister_organization").html(data);
            $("#id_sister_organization").select2({});
          },
          error: function(xhr, status, error) {
            console.log('Error loading sister organizations:', error, xhr.status, xhr.responseText);
          }
        });
      }
  });
  
  
  
  $(document).on('change', "#id_sister_organization", function () {
      var sister_organizationId = $(this).val();
      console.log('Sister org changed to:', sister_organizationId);
      if(sister_organizationId) {
        console.log('Loading branches from:', load_branch_organization_url);
        $.ajax({
          url: load_branch_organization_url,
          type: 'GET',
          data: {
            'sister_organization': sister_organizationId
          },
          success: function (data) {
            console.log('Branches loaded:', data);
            try {
              $("#id_branch").select2('destroy');
            } catch(e) {
              console.log('Select2 destroy error:', e);
            }
            $("#id_branch").html(data);
            $("#id_branch").select2({});
          },
          error: function(xhr, status, error) {
            console.log('Error loading branches:', error, xhr.status, xhr.responseText);
          }
        });
      }
  });


  $(document).on('change', "#id_branch", function () {
    var branchId = $(this).val();
    console.log('Branch changed to:', branchId);
    if(branchId) {
      console.log('Loading departments from:', load_department_url);
      $.ajax({
        url: load_department_url,
        type: 'GET',
        data: {
          'branch': branchId
        },
        success: function (data) {
          console.log('Departments loaded:', data);
          try {
            $("#id_department").select2('destroy');
          } catch(e) {
            console.log('Select2 destroy error:', e);
          }
          $("#id_department").html(data);
          $("#id_department").select2({});
        },
        error: function(xhr, status, error) {
          console.log('Error loading departments:', error, xhr.status, xhr.responseText);
        }
      });
    }
  });


  $(document).on('change', "#id_department", function () {
    var departmentId = $(this).val();
    console.log('Department changed to:', departmentId);
    if(departmentId) {
      console.log('Loading designations from:', load_designation_url);
      $.ajax({
        url: load_designation_url,
        type: 'GET',
        data: {
          'department': departmentId
        },
        success: function (data) {
          console.log('Designations loaded:', data);
          try {
            $("#id_designation").select2('destroy');
          } catch(e) {
            console.log('Select2 destroy error:', e);
          }
          $("#id_designation").html(data);
          $("#id_designation").select2({});
        },
        error: function(xhr, status, error) {
          console.log('Error loading designations:', error, xhr.status, xhr.responseText);
        }
      });
    }
  });
  

  // $("#id_designation").change(function () {
  //   var designationtId = $(this).val();  
  //   $.ajax({                       
  //     url: load_employee_url,
  //     data: {
  //       'designationId': designationtId   
  //     },
  //     success: function (data) { 
  //       $("#id_employee").html(data);  
  //       }
  //   }); 
  // });
  
  
  $(document).ready(function() {
    $("#id_employee").select2({
        
    });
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
    $("#id_designations").select2({
        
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
    $('#employee-payroll-salary-report-table-pdf').print();
    
    return false;
});
  

