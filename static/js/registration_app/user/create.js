
  
$("#id_mother_organization_create").change(function () { 
    var mother_organizationId = $(this).val();  
    $.ajax({                       
    url: load_sister_organization_url,
    
    data: {
        'mother_organization': mother_organizationId   
    },
    success: function (data) { 
        console.log(data);
        $("#id_sister_organization_create").html(data);  
        }
    });
});



$("#id_sister_organization_create").change(function () {
    var sister_organizationId = $(this).val();  
    $.ajax({                       
      url: load_branch_organization_url,
      
      data: {
        'sister_organization': sister_organizationId   
      },
      success: function (data) { 
        console.log(data);
        $("#id_branch_admin_create").html(data);  
        }
    }); 
});



$("#create-mother-organization-admin").modalForm({
    formURL: create_mother_organization_admin_url,
    modalID: "#create-mother-organization-modal-form"
});

$(document).ready(function() {
    $("#id_mother_organization_create").select2({
      dropdownParent: $("#create-mother-organization-modal-form")
    });
  });





$("#create-sister-organization-admin").modalForm({
    formURL: create_sister_organization_admin_url,
    modalID: "#create-sister-organization-admin-modal-form"
});

$(document).ready(function() {
    $("#id_mother_organization_list").select2({
      dropdownParent: $("#create-sister-organization-admin-modal-form")
    });
    $("#id_sister_organization_list").select2({
        dropdownParent: $("#create-sister-organization-admin-modal-form")
      });
  });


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



$("#create-branch_organization_admin").modalForm({
    formURL: branch_organization_admin_url,
    modalID: "#create-branch-organization-admin"
});

$(document).ready(function() {
    $("#id_mother_organization_branch_list").select2({
      dropdownParent: $("#create-branch-organization-admin")
    });
    $("#id_sister_organization_branch_list").select2({
        dropdownParent: $("#create-branch-organization-admin")
      });
    $("#id_branch_admin_list").select2({
    dropdownParent: $("#create-branch-organization-admin")
    });
  });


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


$("#create-user").modalForm({
  formURL: create,
  modalID: "#create-modal"
});

$(document).ready(function() {
    $("#id_mother_organization_regular_form").select2({
        dropdownParent: $("#create-modal")
    });
    $("#id_sister_organization_regular_form").select2({
        dropdownParent: $("#create-modal")
    });
    $("#id_branch_regular_form").select2({
        dropdownParent: $("#create-modal")
    });
});

