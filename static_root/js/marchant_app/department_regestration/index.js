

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
  



$(document).ready(function() {
    $("#id_mother_organization").select2({
        
    });
});

$(document).ready(function() {
    $("#id_sister_organization").select2({
       
    });
});


$(document).ready(function() {
    $("#id_branch").select2({
        
    });
});
    
    
    
$("#id_mother_organization").change(function () { 
    var mother_organizationId = $(this).val();  
    $.ajax({                       
    url: load_sister_organization_url,
    
    data: {
        'mother_organization': mother_organizationId   
    },
    success: function (data) { 
        console.log(data);
        $("#id_sister_organization").html(data);  
        }
    });
});



$("#id_sister_organization").change(function () {
    var sister_organizationId = $(this).val();  
    $.ajax({                       
        url: load_branch_organization_url,
        
        data: {
        'sister_organization': sister_organizationId   
        },
        success: function (data) { 
        console.log(data);
        $("#id_branch").html(data);  
        }
    }); 
});


$("#searchDepartmentReg").keypress(function (e) { 
    console.log('executed')
    if (e.keyCode == 13){
    $("#search-btn").click();
    }
  });
  $("#search-btn").click(function () { 
    console.log('executed')
    console.log($("#searchDepartmentReg").val())
    if($("#searchDepartmentReg").val())
      $.ajax({                       
      url: ajax_search_url,                   
      data: {
        'dept_reg': $("#searchDepartmentReg").val()     
      },
      success: function (data) {   
        $("#dept_reg_List").html(data);  
      }
    });
    else
    location.href = redirect_url
  
  
  });

  var info_messages = document.getElementsByClassName('alert');

  setTimeout(function(){
      for (var i = 0; i < info_messages.length; i ++) {
          // Set display attribute as !important, neccessary when using bootstrap
          info_messages[i].setAttribute('style', 'display:none !important');
      }
  }, 3000);