let education_form_num = 0
let experience_form_num = 0
let biometric_form_num = 0
let skills_form_num=0
/*$('#id_present_division').select2()*/



$('#add_biometric_id').click(
  function(event){
      event.preventDefault()
      biometric_form_num += 1     
      console.log(biometric_form_num)
      let cloned_node=$("#biometric_form").clone()   
      let formRegex = RegExp(`biometric-(\\d){1}-`,'g')
      cloned_node.html(cloned_node.html().replace(formRegex,`biometric-${biometric_form_num}-`))
      cloned_node.appendTo("#biometric_table")        
      $('#biometric_table #id_biometric-TOTAL_FORMS').attr('value', `${biometric_form_num+1}`)
      console.log($('#biometric_table #id_form-TOTAL_FORMS').attr('value'))
  }
)


$('#add_education').click(
  function(event){
     
      event.preventDefault()
      education_form_num += 1      
      let cloned_node=$("#education_form").clone()   
      let formRegex = RegExp(`education-(\\d){1}-`,'g')
      cloned_node.html(cloned_node.html().replace(formRegex, `education-${education_form_num}-`))
      cloned_node.appendTo("#education_table")        
      $('#education_table #id_education-TOTAL_FORMS').attr('value', `${education_form_num+1}`)
      console.log($('#education_table #id_form-TOTAL_FORMS').attr('value'))

    //   console.log($('#education_table').html())
       console.log(education_form_num)

  }
)

$('#add_skills').click(
  function(event){
     
      event.preventDefault()
      skills_form_num += 1      
      let cloned_node=$("#skills_form").clone()   
      let formRegex = RegExp(`skills-(\\d){1}-`,'g')
      cloned_node.html(cloned_node.html().replace(formRegex, `skills-${skills_form_num}-`))
      cloned_node.appendTo("#skills_table")        
      $('#skills_table #id_skills-TOTAL_FORMS').attr('value', `${skills_form_num+1}`)
      //console.log($('#skills_table #id_form-TOTAL_FORMS').attr('value'))

    //   console.log($('#education_table').html())
       console.log(skills_form_num)

  }
)

$('#add_experience').click(
    function(event){
       
        event.preventDefault()
        experience_form_num += 1           
        let cloned_node=$("#experience_form").clone() 
         
        let formRegex = RegExp(`experience-(\\d){1}-`,'g')
        cloned_node.html(cloned_node.html().replace(formRegex, `experience-${experience_form_num}-`))
        cloned_node.appendTo("#experience_table")     
        
       
        $('#experience_table #id_experience-TOTAL_FORMS').attr('value', `${experience_form_num+1}`)
        console.log($('#experience_table #id_experience-TOTAL_FORMS').attr('value'))

  
      
    }
  )

    $("#id_present_division").change(function () {
        
      var divisionId = $(this).val();  

      $.ajax({                       
        url: district_url,
        data: {
          'division': divisionId       
        },
        success: function (data) { 
        
          $("#id_present_district").html(data);  
        }
      });

    });

    $("#id_present_district").change(function () {
     
    var districtId = $(this).val();  
    $.ajax({                       
      url: thana_url,                 
      data: {
        'district': districtId      
      },
      success: function (data) { 
         console.log(data)
        $("#id_present_thana").html(data); 
      }
    });
  });
  $("#id_permanent_division").change(function () {
        
        var divisionId = $(this).val();  
  
        $.ajax({                       
          url: district_url,
          data: {
            'division': divisionId       
          },
          success: function (data) { 
          
            $("#id_permanent_district").html(data);  
          }
        });
  
      });
      $("#id_permanent_district").change(function () {
       
      var districtId = $(this).val();  
      $.ajax({                       
        url: thana_url,                 
        data: {
          'district': districtId      
        },
        success: function (data) { 
           console.log(data)
          $("#id_permanent_thana").html(data); 
        }
      });
    });

    $("#id_department").change(function () {
      var url = $("#personForm").attr("data-cities-url"); 
      var departmentId = $(this).val(); 
      console.log($(this).val())
      $.ajax({                       
        url: dept_url,                    
        data: {
          'departmentID': departmentId       
        },
        
        success: function (data) { 
          console.log(data)
          $("#id_designation").html(data);  
          
        }
      });
  
    });

  
  $("#id_birth_date").attr("type", "date");
  $("#id_joining_date").attr("type", "date");
 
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
  // $("#id_branch").select2().select2("val", 'oneofthevaluehere');
  $(document).ready(function() {
    $("#id_over_time").select2({
     
    });
  });
  $(document).ready(function() {
    $("#id_blood_group").select2({
     
    });
  });
  $(document).ready(function() {
    $("#id_present_district").select2({
     
    });
  });
  $(document).ready(function() {
    $("#id_permanent_division").select2({
     
    });
  });
  $(document).ready(function() {
    $("#id_present_division").select2({
     
    });
  });
  $(document).ready(function() {
    $("#id_permanent_district").select2({
     
    });
  });
  $(document).ready(function() {
    $("#id_present_thana").select2({
     
    });
  });
  $(document).ready(function() {
    $("#id_permanent_thana").select2({
     
    });
  });
  $(document).ready(function() {
    $("#id_department").select2({
     
    });
  });
  $(document).ready(function() {
    $("#id_marital_status").select2({
     
    });
  });
  $(document).ready(function() {
    $("#id_nationality").select2({
     
    });
  });
  $(document).ready(function() {
    $("#id_designation").select2({
     
    });
  });
  $(document).ready(function() {
    $("#id_user").select2({
     
    });
  });
  $(document).ready(function() {
    $("#id_leave_approver").select2({
     
    });
  });
  $(document).ready(function() {
    $("#id_attendance_without_salary_status").select2({
     
    });
  });
  $(document).ready(function() {
    $("#id_working_place").select2({
     
    });
  });
 
  $(document).ready(function() {
    $("#id_gender").select2({
     
    });
  });
    // $('#id_permanent_thana').select2();

    // $("#id_present_division").change(function () {
      
     
    // });
  //   $(function() {
    
  //     $('#id_birth_date').datepicker({
  //       format: 'yyyy-mm-dd'
  // })
  // });
  // $(function() {
  
  //   $('#id_joining_date').datepicker({
  //     format: 'yyyy-mm-dd'
  //   })
      
  // });


   
$("#id_mother_organization").change(function () { 
  var mother_organizationId = $(this).val();  
  $.ajax({                       
  url: load_sister_organization_url,
  
  data: {
      'mother_organization': mother_organizationId   
  },
  success: function (data) { 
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
      $("#id_branch").html(data);  
      }
  }); 
});


$("#id_branch").change(function () {
  var load_branch_organization_url = $(this).val();  
  $.ajax({                       
    url: load_department_url,
    
    data: {
      'branch': load_branch_organization_url   
    },
    success: function (data) { 
      $("#id_department").html(data);  
      }
  }); 
});



$("#id_branch").change(function () {
  var branchId = $(this).val();  
  $.ajax({                       
    url: load_department_url,
    
    data: {
      'branch': branchId   
    },
    success: function (data) { 
      $("#id_department").html(data);  
      }
  }); 
});

$("#id_branch").change(function () {
  var branchId = $(this).val();  
  $.ajax({                       
    url: load_shift_name_url,
    
    data: {
      'branch': branchId   
    },
    success: function (data) { 
      $("#id_shift_name").html(data);  
      }
  }); 
});

$("#id_branch").change(function () {
  var branchId = $(this).val();  
  $.ajax({                       
    url: load_emp,
    
    data: {
      'branch': branchId   
    },
    success: function (data) { 
      // console.log(data);
      $("#id_leave_approver").html(data);  
      }
  }); 
});
$("#id_branch").change(function () {
  var branchId = $(this).val();  
  $.ajax({                       
    url: load_work_place_url,
    
    data: {
      'branch': branchId   
    },
    success: function (data) { 
      console.log(data);
      $("#id_working_place").html(data);  
      }
  }); 
});

$(document).ready(function() {
  $("#id_shift_name").select2({
  });
});


$("#id_branch").change(function () {
  var branchId = $(this).val();  
  $.ajax({                       
    url: load_attendance_device_url,
    data: {
      'branch': branchId   
    },
    success: function (data) { 
      for(i=0; i<=biometric_form_num; i++){
      $(`#id_biometric-${i}-device`).html(data);  
      }
    }
  }); 
});


$("#id_department").change(function () {
  // var branchId = branchId  
  //console.log(branchId)
  if (branchId){
    $.ajax({                       
      url: load_attendance_device_url,
      data: {
        'branch': branchId   
      },
      success: function (data) { 
        for(i=0; i<=biometric_form_num; i++){
        $(`#id_biometric-${i}-device`).html(data);  
        }
      }
    }); 
  }

});


$("#id_branch").change(function () {
  var branchId = $(this).val();  
  $.ajax({                       
    url: load_skills,
    data: {
      'branch': branchId   
    },
    success: function (data) { 
      for(i=0; i<=skills_form_num; i++){
      $(`#id_skills-${i}-skills`).html(data);  
      }
    }
  }); 
});


$("#id_department").change(function () {
  // var branchId = branchId  
  //console.log(branchId)
  if (branchId){
    $.ajax({                       
      url: load_skills,
      data: {
        'branch': branchId   
      },
      success: function (data) { 
        for(i=0; i<=skills_form_num; i++){
          $(`#id_skills-${i}-skills`).html(data);  
        }
      }
    }); 
  }

});

// File upload: show filename + remove button on select
$(document).on('change', '.btn-upload-cert input[type=file], .btn-upload-doc input[type=file]', function () {
  var file = this.files[0];
  var $row = $(this).closest('.row');
  var $display = $row.find('.file-display');
  if (file) {
    var sizeKB = file.size / 1024;
    var sizeStr = sizeKB > 1024 ? (sizeKB / 1024).toFixed(1) + ' MB' : sizeKB.toFixed(1) + ' KB';
    var ext = file.name.split('.').pop().toUpperCase();
    $display.find('.file-name').text(file.name);
    $display.find('.file-meta').text(ext + ' File  ' + sizeStr);
    $display.show();
  }
});

// File remove: clear input and hide display
$(document).on('click', '.file-remove-btn', function () {
  var $row = $(this).closest('.row');
  $row.find('input[type=file]').val('');
  $row.find('.file-display').hide().find('.file-name, .file-meta').text('');
});

$("select").change(function () {
  var skill_name=$(this).attr('name');
  console.log(this)
  var form_id_name=$(this).attr('id');
  var form_id=form_id_name.split('-')[1]
  console.log(form_id)
  if(skill_name.indexOf('-skill')!=-1){
    var skill_ID=$(this).val()
    console.log(skill_ID)
    $.ajax({                       
      url: load_skill_process,
      
      data: {
        'skill': skill_ID   
      },
      success: function (data) { 
        console.log(data);
        $(`#id_skills-${form_id}-process`).html(data); 
        }
    }); 

  }
});