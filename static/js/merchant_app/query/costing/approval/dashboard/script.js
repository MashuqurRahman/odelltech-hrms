$("#searchCosting").keypress(function (e) { 
    if (e.keyCode == 13){
    $("#searchBtn").click();
    }
  });

  $("#searchBtn").click(function () { 
    if($("#searchCosting").val())
      $.ajax({                       
      url: searchURL,                   
      data: {
        'search_input': $("#searchCosting").val()     
      },
      success: function (data) {   
        $("#styleCostingList").html(data);
      }
    });
    else
    location.href = searchURL
  });