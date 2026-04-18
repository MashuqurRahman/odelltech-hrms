$('#year').change(function(){
    var year=$(this).children("option:selected").val();
    if (year){
        year=year
    }
    else{
        year=2020
    }
    console.log(year)
    $.ajax({                       
       url: "{% url 'ajax_calender' %}",                 
       data: {
         'year':year       
       },
       success: function (data) {   
         $("#calender-replace").html(data);  
         console.log(data.year_dict)
       }
    });
     
   })
   $(document).ready(function(){
    $('#friday').change((e)=>{ 
        if(e.target.checked){
          console.log('friday')
        var a = $("#check-rows").children("tr").each(function(){
            
          if($(this).find('#date-id').text().trim()=="Friday"){
           
            $(this).find('#date-checkbox').attr("checked",true);
            $(this).find('#description').attr("value",'weekly-holiday-friday');
            // console.log($(this).find('#description'))
          }
      }); 
        } 
        else{
              
        var a = $("#check-rows").children("tr").each(function(){
          
          if($(this).find('#date-id').text().trim()=="Friday"){
            $(this).find('#date-checkbox').attr("checked",false);
            $(this).find('#description').attr("value",'');
            }
          }); 
        } 
      });
   });



  $('#saturday').change((e)=>{ 
    
    if(e.target.checked){
      

    var a = $("#check-rows").children("tr").each(function(){
      if($(this).find('#date-id').text().trim()=="Saturday"){
        
        $(this).find('#date-checkbox').attr("checked",true);
        $(this).find('#description').attr("value",'weekly-holiday-saturday');
        console.log($(this).find('#description'))
      }
  }); 
    } 
    else{
          
    var a = $("#check-rows").children("tr").each(function(){
      if($(this).find('#date-id').text().trim()=="Saturday"){
        $(this).find('#date-checkbox').attr("checked",false);
        $(this).find('#description').attr("value",'');
      }
  }); 
    } 
  });
  $('#sunday').change((e)=>{ 
    
    if(e.target.checked){
      

    var a = $("#check-rows").children("tr").each(function(){
      if($(this).find('#date-id').text().trim()=="Sunday"){
        
        $(this).find('#date-checkbox').attr("checked",true);
        $(this).find('#description').attr("value",'weekly-holiday-sunday');
        console.log($(this).find('#description'))
      }
  }); 
    } 
    else{
          
    var a = $("#check-rows").children("tr").each(function(){
      
      if($(this).find('#date-id').text().trim()=="Sunday"){
        $(this).find('#date-checkbox').attr("checked",false);
        $(this).find('#description').attr("value",'');
      }
  }); 
    } 
  });
  $('#monday').change((e)=>{ 
    
    if(e.target.checked){
      

    var a = $("#check-rows").children("tr").each(function(){
      if($(this).find('#date-id').text().trim()=="Monday"){
        
        $(this).find('#date-checkbox').attr("checked",true);
        $(this).find('#description').attr("value",'weekly-holiday-monday');
        console.log($(this).find('#description'))
      }
  }); 
    } 
    else{
          
    var a = $("#check-rows").children("tr").each(function(){
      
      if($(this).find('#date-id').text().trim()=="Monday"){
        $(this).find('#date-checkbox').attr("checked",false);
        $(this).find('#description').attr("value",'');
      }
  }); 
    } 
  });
  $('#tuesday').change((e)=>{ 
    
    if(e.target.checked){
      

    var a = $("#check-rows").children("tr").each(function(){
      if($(this).find('#date-id').text().trim()=="Tuesday"){
        
        $(this).find('#date-checkbox').attr("checked",true);
        $(this).find('#description').attr("value",'weekly-holiday-tuesday');
        console.log($(this).find('#description'))
      }
  }); 
    } 
    else{
          
    var a = $("#check-rows").children("tr").each(function(){
      
      if($(this).find('#date-id').text().trim()=="Tuesday"){
        $(this).find('#date-checkbox').attr("checked",false);
        $(this).find('#description').attr("value",'');
      }
  }); 
    } 
  });
  $('#wednesday').change((e)=>{ 
    
    if(e.target.checked){
      

    var a = $("#check-rows").children("tr").each(function(){
      if($(this).find('#date-id').text().trim()=="Wednesday"){
        
        $(this).find('#date-checkbox').attr("checked",true);
        $(this).find('#description').attr("value",'weekly-holiday-wednesday');
        console.log($(this).find('#description'))
      }
  }); 
    } 
    else{
          
    var a = $("#check-rows").children("tr").each(function(){
      
      if($(this).find('#date-id').text().trim()=="Wednesday"){
        $(this).find('#date-checkbox').attr("checked",false);
        $(this).find('#description').attr("value",'');
      }
  }); 
    } 
  })
  $('#wednesday').change((e)=>{ 
    
    if(e.target.checked){
      

    var a = $("#check-rows").children("tr").each(function(){
      if($(this).find('#date-id').text().trim()=="Wednesday"){
        
        $(this).find('#date-checkbox').attr("checked",true);
        $(this).find('#description').attr("value",'weekly-holiday-wednesday');
        console.log($(this).find('#description'))
      }
  }); 
    } 
    else{
          
    var a = $("#check-rows").children("tr").each(function(){
      
      if($(this).find('#date-id').text().trim()=="Wednesday"){
        $(this).find('#date-checkbox').attr("checked",false);
        $(this).find('#description').attr("value",'');
      }
  }); 
    } 
  })
  
  $('#thursday').change((e)=>{ 
    
    if(e.target.checked){
    var a = $("#check-rows").children("tr").each(function(){
      if($(this).find('#date-id').text().trim()=="Thursday"){
        $(this).find('#date-checkbox').attr("checked",true);
        $(this).find('#description').attr("value",'weekly-holiday-thursday');
      }
  }); 
    } 
    else{
          
    var a = $("#check-rows").children("tr").each(function(){
      
      if($(this).find('#date-id').text().trim()=="Thursday"){
        $(this).find('#date-checkbox').attr("checked",false);
        $(this).find('#description').attr("value",'');
      }
  }); 
    } 
  })



$("#govt").change((e)=>{
  if(e.target.checked){
    const m=['21-2','26-3','14-4','1-5','16-12','25-12']
    var a =$("#check-rows").children("tr").each(function(){
      var t=$(this).find('#date-checkbox').val();
      const after_date = t.split('-');
      t=after_date[0].concat('-',after_date[1]);
      if(t==m[0]){
        $(this).find('#date-checkbox').attr("checked",true);
        $(this).find('#description').attr("value",'International Mother Language Day');
      } else if(t==m[1]){
        $(this).find('#date-checkbox').attr("checked",true);
        $(this).find('#description').attr("value",'Independence Day');
      }else if(t==m[2]){
        $(this).find('#date-checkbox').attr("checked",true);
        $(this).find('#description').attr("value",'Pohela Boishakh');
      }else if(t==m[3]){
        $(this).find('#date-checkbox').attr("checked",true);
        $(this).find('#description').attr("value",'International Workers Day');
      }else if(t==m[4]){
        $(this).find('#date-checkbox').attr("checked",true);
        $(this).find('#description').attr("value",'Victory day');
      }else if(t==m[5]){
        $(this).find('#date-checkbox').attr("checked",true);
        $(this).find('#description').attr("value",'Christmas(Borodin)');
      }
    });
  }
  else{
    const m=['21-2','26-3','14-4','1-5','16-12','25-12']
    var a =$("#check-rows").children("tr").each(function(){
      var t=$(this).find('#date-checkbox').val();
      const after_date=t.split('-');
      t=after_date[0].concat('-',after_date[1]);
      if(t==m[0]){
        $(this).find('#date-checkbox').attr("checked",false);
        $(this).find('#description').attr("value",'');
      } else if(t==m[1]){
        $(this).find('#date-checkbox').attr("checked",false);
        $(this).find('#description').attr("value",'');
      }else if(t==m[2]){
        $(this).find('#date-checkbox').attr("checked",false);
        $(this).find('#description').attr("value",'');
      }else if(t==m[3]){
        $(this).find('#date-checkbox').attr("checked",false);
        $(this).find('#description').attr("value",'');
      }else if(t==m[4]){
        $(this).find('#date-checkbox').attr("checked",false);
        $(this).find('#description').attr("value",'');
      }else if(t==m[5]){
        $(this).find('#date-checkbox').attr("checked",false);
        $(this).find('#description').attr("value",'');
      }
    });
  }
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


$(document).ready(function() {
  $("#id_sister_organization").select2({
      
  });
});


$(document).ready(function() {
  $("#id_branch").select2({
      
  });
});



$(document).ready(function() {
  $("#id_mother_organization").select2({
      
  });
});
