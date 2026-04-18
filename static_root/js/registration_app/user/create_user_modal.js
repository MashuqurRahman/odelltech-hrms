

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
  

  
  
  $(function () {
  
 
  // Create User button opens form in modal with id="create-user"
  $("#create-user").modalForm({
      formURL: create,
      modalID: "#create-modal"
  });
  

  
  $("#create-sister-organization-admin").modalForm({
    formURL: create_sister_organization_admin_url,
    modalID: "#create-sister-organization-admin-modal-form"
  });
  
  $("#create-branch_organization_admin").modalForm({
    formURL: branch_organization_admin_url,
    modalID: "#create-branch-organization-admin"
  });
  
    $(".update-user").each(function () {
        $(this).modalForm({formURL: $(this).data("form-url")}); 
    });
  
  });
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
  