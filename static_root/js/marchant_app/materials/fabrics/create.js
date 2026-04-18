$(document).ready(function() {
    $("#id_fabric_type").select2({
        
    });
  });

  $(document).ready(function() {
    $("#id_fabric").select2({
        
    });
  });


  $(document).ready(function() {
    $("#id_mill_type").select2({
        
    });
  });

  $(document).ready(function() {
    $("#id_mill_origin").select2({
        
    });
  });

  $(document).ready(function() {
    $("#id_unit").select2({
        
    });
  });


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
    // var a = document.getElementById('style_id').innerHTML
    // let style = document.getElementById("style_id").innerHTML;
    // console.log('get style', style);
    if($("#search_fabric").val())
      $.ajax({                       
      url: ajax_search_url,                   
      data: {
        'search_input': $("#search_fabric").val(),
        'style_id': document.getElementById("style_id").innerHTML
      },
      success: function (data) {   
        $("#fabric_list").html(data); 
        console.log(data) 
      }
    });
    else
    location.href = redirect_url
  });
  
  

    