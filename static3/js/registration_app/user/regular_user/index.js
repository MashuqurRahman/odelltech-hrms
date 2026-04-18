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
  
  $("#create-regular-user").modalForm({
    formURL: create,
    modalID: "#create-regular-user-form"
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
  
     
  