
  
  
  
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
    var departmentId = $(this).val();  
    $.ajax({                       
      url: load_designation_url,
      
      data: {
        'department': departmentId   
      },
      success: function (data) { 
        console.log(data);
        $("#id_designation").html(data);  
        }
    }); 
  });
  

  $("#id_designation").change(function () {
    var designationId = $(this).val();  
    $.ajax({                       
      url: load_employee_url,
      
      data: {
        'designationId': designationId   
      },
      success: function (data) { 
        console.log(data);
        $("#id_employee").html(data);  
        }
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

  