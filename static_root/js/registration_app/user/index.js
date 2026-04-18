function SweetDelete(e,href){
    e.preventDefault()
    console.log("Event Fired")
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
  
  
  // Create book button opens form in modal with id="create-modal"
  $("#create-user").modalForm({
      formURL: create,
      modalID: "#create-modal"
  });
  
    $(".update-user").each(function () {
        console.log($(this).data("form-url"))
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
