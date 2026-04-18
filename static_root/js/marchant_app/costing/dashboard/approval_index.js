



$("#costing_approval").keypress(function (e) { 
    if (e.keyCode == 13){
    $("#search-btn").click();
    }
  });
  $("#search-btn").click(function () { 
    console.log('worked')
    console.log($("#costing_approval").val())
    if($("#costing_approval").val())
      $.ajax({                       
      url: ajax_search_url,                   
      data: {
        'search_input': $("#costing_approval").val()     
      },
      success: function (data) {   
        $("#style_costing_list").html(data); 
        console.log(data) 
      }
    });
    else
    location.href = ajax_search_url
  });
  
