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

  $("#searchDepartmentReg").keypress(function (e) {
    if (e.keyCode == 13){
      $("#searchBtn").click();
    }
});

$("#searchBtn").click(function () {
    if($("#searchDepartmentReg").val())
      $.ajax({                       
      url: ajax_search_url,                   
      data: {
        'dept_reg': $("#searchDepartmentReg").val()     
      },
      success: function (data) { 
        $("#deptRegList").html(data);  
      }
    });
    else
    location.href = redirect_url   
});