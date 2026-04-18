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
  
  
  // Create Mother organization button opens form in modal with id="mother-rganization"
  $("#mother-rganization").modalForm({
      formURL: create,
      modalID: "#create-modal"
  });
  // Update Mother organization button opens form in modal with class="mother-rganization"
    $(".mother-organization").each(function () {
        $(this).modalForm({formURL: $(this).data("form-url")}); 
    });
  
  });
  

  $(document).ready(function() {
    $("#id_mother_admin").select2({
      
    });
  });



  $("#searchMotherOrganization").keypress(function (e) { 
    if (e.keyCode == 13){
    $("#search-btn").click();
    }
  });
  $("#search-btn").click(function () { 
    console.log($("#searchMotherOrganization").val())
    if($("#searchMotherOrganization").val())
      $.ajax({                       
      url: ajax_search_url,                   
      data: {
        'mother_organization': $("#searchMotherOrganization").val()     
      },
      success: function (data) {   
        $("#mother-organization").html(data);  
      }
    });
    else
    location.href = redirect_url
  });