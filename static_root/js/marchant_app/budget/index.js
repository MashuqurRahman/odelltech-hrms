

  $("#search_budget").keypress(function (e) { 
    if (e.keyCode == 13){
    $("#search-btn").click();
    }
  });
  $("#search-btn").click(function () { 
    console.log('worked')
    console.log($("#search_budget").val())
    if($("#search_budget").val())
      $.ajax({                       
      url: ajax_search_url,                   
      data: {
        'search_input': $("#search_budget").val()     
      },
      success: function (data) {   
        $("#budget").html(data); 
        console.log(data) 
      }
    });
    else
    location.href = ajax_search_url
  });
  

