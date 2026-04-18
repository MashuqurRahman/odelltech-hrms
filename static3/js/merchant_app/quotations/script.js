$( document ).ready(function() {    
    $('select').select2();
});
console.log("OK")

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
  
$("#searchStyle").keypress(function (e) { 
    if (e.keyCode == 13){
    $("#searchBtn").click();
    }
  });
  
$("#searchBtn").click(function () {
  console.log($("#searchStyle").val())
  if($("#searchStyle").val())
    $.ajax({                       
    url: ajax_search_url,                   
    data: {
      'search_input': $("#searchStyle").val()     
    },
    success: function (data) {   
      $("#styleList").html(data);
    }
  });
  else
  location.href = ajax_search_url
});

// setTimeout(function () {
//     document.getElementById('divID').style.display = 'none'
// }, 2000)
$('#id_accesory').change(function() {
     
    var accessory = $(this).val()
   
    $.ajax({
      url: ajax_quotation_accessory_unit_load_url,
      data: {
        "accessory_id" : accessory,
      },
      success : function (data) {
        
        $('#id_unit').html(data)
      }
    })
  })