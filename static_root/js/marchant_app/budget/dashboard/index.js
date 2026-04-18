
  $("#search_budget_dashboard").keypress(function (e) { 
    if (e.keyCode == 13){
    $("#search-btn").click();
    }
  });
  $("#search-btn").click(function () { 
    console.log('worked')
    console.log($("#search_budget_dashboard").val())
    if($("#search_budget_dashboard").val())
      $.ajax({                       
      url: ajax_search_url,                   
      data: {
        'search_input': $("#search_budget_dashboard").val()     
      },
      success: function (data) {   
        $("#budget_dashboard").html(data); 
        console.log(data) 
      }
    });
    else
    location.href = ajax_search_url
  });
  


  