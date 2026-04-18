



$("#search_costing").keypress(function (e) { 
    if (e.keyCode == 13){
    $("#search-btn").click();
    }
  });
  $("#search-btn").click(function () { 
    console.log('worked')
    console.log($("#search_costing").val())
    if($("#search_costing").val())
      $.ajax({                       
      url: ajax_search_url,                   
      data: {
        'search_input': $("#search_costing").val()     
      },
      success: function (data) {   
        $("#style_costing_list").html(data); 
        console.log(data) 
      }
    });
    else
    location.href = ajax_search_url
  });
  
