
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
        
    $(document).ready(function() {
        $("#id_eid_name").select2({
            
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
    


    $("#searchAttendanceBonus").keypress(function (e) { 
        console.log('worked')
        if (e.keyCode == 13){
        $("#search-btn").click();
        }
      });
      $("#search-btn").click(function () { 
        console.log('worked')
        console.log($("#searchAttendanceBonus").val())
        if($("#searchAttendanceBonus").val())
          $.ajax({                       
          url: ajax_search_url,                   
          data: {
            'attendance_bonus': $("#searchAttendanceBonus").val()     
          },
          success: function (data) {   
            $("#attendance_bonus").html(data);  
          }
        });
        else
        location.href = redirect_url
      
      
      });