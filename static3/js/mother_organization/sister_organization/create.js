
$(document).ready(function() {
  $("#id_thana").select2({
  });
});

$(document).ready(function() {
    $("#id_district").select2({
  
    });
  });
$(document).ready(function() {
    $("#id_division").select2({
      
    });
  });
$(document).ready(function() {
    $("#id_mother_organization").select2({
     
    });
  });
 
$(document).ready(function() {
    $("#id_sister_admin").select2({
     
    });
  });



$("#id_division").change(function () {
        
    var divisionId = $(this).val();  

    $.ajax({                       
      url: district_url,
      data: {
        'division': divisionId       
      },
      success: function (data) { 
      
        $("#id_district").html(data);  
      }
    });

  });
  $("#id_district").change(function () {
   
  var districtId = $(this).val();  
  $.ajax({                       
    url: thana_url,                 
    data: {
      'district': districtId      
    },
    success: function (data) { 
       console.log(data)
      $("#id_thana").html(data); 
    }
  });
});
