
$("#searchCosting").keypress(function (e) { 
    if (e.keyCode == 13){
    $("#searchBtn").click();
    }
  });

  $("#searchBtn").click(function () { 
    if($("#searchCosting").val())
      $.ajax({                       
      url: ajax_search_url,                   
      data: {
        'search_input': $("#searchCosting").val()     
      },
      success: function (data) {   
        $("#styleCostingList").html(data);
      }
    });
    else
    location.href = ajax_search_url
  });