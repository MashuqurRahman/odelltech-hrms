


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
  
  $(document).ready(function() {
      $("#id_sister_organization").select2({
        
      });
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
  
  
  

  $("#searchBranch").keypress(function (e) { 
    if (e.keyCode == 13){
    $("#search-btn").click();
    }
  });
  $("#search-btn").click(function () { 
    console.log($("#searchBranch").val())
    if($("#searchBranch").val())
      $.ajax({                       
      url: ajax_search_url,                   
      data: {
        'branch': $("#searchBranch").val()     
      },
      success: function (data) {   
        $("#branchList").html(data);  
      }
    });
    else
    location.href = redirect_url
  });