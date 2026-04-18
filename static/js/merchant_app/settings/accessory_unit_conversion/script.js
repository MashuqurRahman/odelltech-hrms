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

$("#id_type").change(function () {
    var typeID = $(this).val();  
    $.ajax({                       
      url: unitURL,      
      data: {
        'typeID': typeID   
      },
      success: function (data) {
        $("#id_from_unit").html(data);  
        $("#id_to_unit").html(data);  
        }
    }); 
  });