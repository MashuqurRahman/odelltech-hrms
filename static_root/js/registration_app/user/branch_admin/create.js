$("#id_mother_organization_branch_list").change(function () { 
    var mother_organizationId = $(this).val();  
    $.ajax({                       
    url: load_sister_organization_url,
    
    data: {
        'mother_organization': mother_organizationId   
    },
    success: function (data) { 
        console.log(data);
        $("#id_sister_organization_branch_list").html(data);  
        }
    });
});



$("#id_sister_organization_branch_list").change(function () {
    var sister_organizationId = $(this).val();  
    $.ajax({                       
      url: load_branch_organization_url,
      
      data: {
        'sister_organization': sister_organizationId   
      },
      success: function (data) { 
        console.log(data);
        $("#id_branch_admin_list").html(data);  
        }
    }); 
});

$(document).ready(function() {
    $("#id_mother_organization_branch_list").select2({
      dropdownParent: $("#create-branch-organization-admin-form")
    });
    $("#id_sister_organization_branch_list").select2({
        dropdownParent: $("#create-branch-organization-admin-form")
      });
      $("#id_branch_admin_list").select2({
        dropdownParent: $("#create-branch-organization-admin-form")
      });
  });


