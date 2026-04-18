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
  


$("#id_fabric").change(function () {
  var fabricId = $(this).val();  
  $.ajax({                       
    url: load_fabric_url,
    
    data: {
      'fabric_id': fabricId
    },
    success: function (data) { 
      console.log(data)
      $("#fabric_type").html(`${data['fabric_json'].fabric_type}`); 
      $("#fabric_name").html(`${data['fabric_json'].fabric_name}`); 
      $("#fabric_total_uses").html(`${data['fabric_json'].total_uses}`); 
      $("#fabric_unit").html(`${data['fabric_json'].unit}`);
      $("#total_cost").html(`<td class="col-md-2" id="total_cost">0</td>`);
      }
  });

});




$(document).ready(function() {
  $("#id_fabric").select2({
      
  });
});

