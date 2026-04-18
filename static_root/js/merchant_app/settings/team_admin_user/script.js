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

  $( document ).ready(function() {    
    $('select').select2();
});


$("#id_department").change(function () {
    var departmentId = $(this).val();  
    $.ajax({                       
      url: load_team_url,      
      data: {
        'department': departmentId   
      },
      success: function (data) { 
        $("#id_team").html(data);  
        }
    }); 
  });

$("#searchTeamAdmin").keypress(function (e) {
if (e.keyCode == 13){
$("#searchBtn").click();
}
});

$("#searchBtn").click(function () { 
if($("#searchTeamAdmin").val())
    $.ajax({                       
    url: ajax_search_url,                   
    data: {
    'team_name': $("#searchTeamAdmin").val()     
    },
    success: function (data) {   
    $("#teamAdminList").html(data);  
    }
}); 
});