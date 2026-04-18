
$("#id_mother_organization_list").change(function () { 
    var mother_organizationId = $(this).val();  
    $.ajax({                       
    url: load_sister_organization_url,
    
    data: {
        'mother_organization': mother_organizationId   
    },
    success: function (data) { 
        console.log(data);
        $("#id_sister_organization_list").html(data);  
        }
    });
});

$(document).ready(function() {
    $("#id_mother_organization_list").select2({
      dropdownParent: $("#create-sister-organization-admin-modal-form")
    });
    $("#id_sister_organization_list").select2({
        dropdownParent: $("#create-sister-organization-admin-modal-form")
      });
  });


