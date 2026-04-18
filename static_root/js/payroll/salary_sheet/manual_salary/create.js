$("#id_branch").change(function () {
    var branchId = $(this).val();  
    $.ajax({                       
      url: load_emp,
      
      data: {
        'branch': branchId   
      },
      success: function (data) { 
        console.log(data);
        $("#id_employee").html(data);  
        }
    }); 
  });