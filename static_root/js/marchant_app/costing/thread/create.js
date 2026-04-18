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


$("#id_thread").change(function () {
  var threadId = $(this).val();  
  $.ajax({                       
    url: load_thread_url,
    
    data: {
      'thread_id': threadId
    },
    success: function (data) { 
      console.log(data);
      $("#thread_count").html(`${data['thread_json'].count}`); 
      $("#thread_total_uses").html(`${data['thread_json'].total_uses}`); 
      $("#thread_unit").html(`${data['thread_json'].unit}`); 
      }
  }); 
});


$(document).ready(function() {
  $("#id_thread").select2({
      
  });
});
