

  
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
      url: load_sample_section_url,
      
      data: {
        'branch': branchId   
      },
      success: function (data) { 
        $("#id_sample_section").html(data);  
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
    $("#id_style").select2({
        
    });
  });

  $(document).ready(function() {
    $("#id_sample_section").select2({
        
    });
  });
  