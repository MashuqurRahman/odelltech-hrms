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



$(function () {

  $(".update-superuser-user").each(function () {
      $(this).modalForm({formURL: $(this).data("form-url")}); 
  });

  $(".update-mother-organization-user").each(function () {
    $(this).modalForm({formURL: $(this).data("form-url")}); 
  });

  $(".update-sister-organization-user").each(function () {
    $(this).modalForm({formURL: $(this).data("form-url")}); 
  });

  $(".update-branch-user").each(function () {
    $(this).modalForm({formURL: $(this).data("form-url")}); 
  });
  
});


$(document).ready(function() {
  $("#id_mother_organization_update").select2({
    dropdownParent: $("#update-mother-organization-admin-modal-form")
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
