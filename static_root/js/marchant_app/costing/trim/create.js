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
  
  
  
  $("#search_fabric").keypress(function (e) { 
    if (e.keyCode == 13){
    $("#search-btn").click();
    }
  });
  $("#search-btn").click(function () { 
    console.log('worked')
    console.log($("#search_fabric").val())
    if($("#search_fabric").val())
      $.ajax({                       
      url: ajax_search_url,                   
      data: {
        'search_input': $("#search_fabric").val()     
      },
      success: function (data) {   
        $("#fabric_list").html(data); 
        console.log(data) 
      }
    });
    else
    location.href = redirect_url
  });
  


$("#id_trim").change(function () {
  var trimId = $(this).val();  
  $.ajax({                       
    url: load_trim_url,
    
    data: {
      'trim_id': trimId
    },
    success: function (data) { 
      console.log(data);
      $("#trim_name").html(`${data['trim_json'].name}`); 
      $("#trim_total_uses").html(`${data['trim_json'].total_uses}`); 
      $("#trim_unit").html(`${data['trim_json'].unit}`); 
      }
  }); 
});



$(document).ready(function() {
  $("#id_trim").select2({
      
  });
});





// $("#search_fabric").keypress(function (e) { 
//   if (e.keyCode == 13){
//   $("#search-btn").click();
//   }
// });
