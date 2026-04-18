function SweetDelete(e,href){
    e.preventDefault()
    console.log("Event Fired")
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

$("#search_specification").keypress(function (e) { 
    if (e.keyCode == 13){
    $("#search-btn").click();
    }
  });
  $("#search-btn").click(function () { 
    console.log('worked')
    console.log($("#search_specification").val())
    if($("#search_specification").val())
      $.ajax({                       
      url: ajax_search_url,                   
      data: {
        'search_input': $("#search_specification").val()     
      },
      success: function (data) {   
        $("#style_specification").html(data); 
        console.log(data) 
      }
    });
    else
    location.href = ajax_search_url
  });