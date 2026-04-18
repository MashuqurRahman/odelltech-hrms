function SweetDelete(e, href) {
  e.preventDefault();
  var self = $(this);
  Swal.fire({
    title: "Are you sure?",
    text: "You won't be able to revert this!",
    icon: "warning",
    showCancelButton: true,
    confirmButtonColor: "#3085d6",
    cancelButtonColor: "#d33",
    confirmButtonText: "Yes, delete it!",
  }).then((result) => {
    if (result.isConfirmed) {
      Swal.fire("Deleted!", "Your file has been deleted.", "success");
      location.href = href;
    }
  });
}

$( document ).ready(function() {    
  $('select').select2();
});

$("#id_section").change(function () {
  var section = $(this).val();  
  $.ajax({                       
    url: load_department_url,      
    data: {
      'section': section   
    },
    success: function (data) { 
      $("#id_department").html(data);  
      }
  }); 
});
