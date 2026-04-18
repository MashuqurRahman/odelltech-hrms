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


$(document).ready(function() {
    $("#id_mother_organization").select2({
      
        });
    });
 
      
    $("#searchSisterOrganization").keypress(function (e) { 
      if (e.keyCode == 13){
      $("#search-btn").click();
      }
    });
    $("#search-btn").click(function () { 
      console.log($("#searchSisterOrganization").val())
      if($("#searchSisterOrganization").val())
        $.ajax({                       
        url: ajax_search_url,                   
        data: {
          'sister_organization': $("#searchSisterOrganization").val()     
        },
        success: function (data) {   
          $("#sisterList").html(data);  
        }
      });
      else
      location.href = redirect_url
    });