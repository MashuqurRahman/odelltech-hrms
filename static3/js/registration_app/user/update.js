

// $(document).ready(function() {
//     $("#id_mother_organization_update").select2({
//       dropdownParent: $("#update-mother-organization-admin-modal-form")
//     });
//   });


 



$("#id_mother_organization_update_super_admin_list").change(function () { 
    var mother_organizationId = $(this).val();  
    $.ajax({                       
    url: load_sister_organization_url,
    
    data: {
        'mother_organization': mother_organizationId   
    },
    success: function (data) { 
        console.log(data);
        $("#id_sister_organization_update_super_admin_list").html(data);  
        }
    });
});



$("#id_sister_organization_update_super_admin_list").change(function () {
    var sister_organizationId = $(this).val();  
    $.ajax({                       
      url: load_branch_organization_url,
      
      data: {
        'sister_organization': sister_organizationId   
      },
      success: function (data) { 
        console.log(data);
        $("#id_branch_update_super_admin_list").html(data);  
        }
    }); 
});


$(document).ready(function() {
    $("#id_mother_organization_update").select2({
      dropdownParent: $("#update-mother-organization-admin-modal-form")
    });
  });


// $(document).ready(function() {
//     $("#id_sister_organization_update_super_admin_list").select2({
        
//     });
//   });