// $( document ).ready(function() {    
//     $('select').select2();
// });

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

let garment_details_form_num = 0

  $('#add_garment_details_form').click(
    function(event){
      event.preventDefault()
      garment_details_form_num += 1  
      console.log(garment_details_form_num)         
      let cloned_node=$("#garment_details_form").clone() 
        
      let formRegex = RegExp(`garment_formset-(\\d){1}-`,'g')
      cloned_node.html(cloned_node.html().replace(formRegex, `garment_formset-${garment_details_form_num}-`))
      cloned_node.appendTo("#garment_details_table")     
      
      $('#garment_details_table #id_garment_formset-TOTAL_FORMS').attr('value', `${garment_details_form_num+1}`)
    }
  )
  
  $('#remove_garment_details_form').click(
    function(event){
      event.preventDefault()
      garment_details_form_num -= 1  
      const list = document.getElementById("garment_details_table");
      if (list.firstElementChild < list.lastElementChild){
        list.removeChild(list.lastElementChild);
        console.log()
      }
      
    }
  )

  let contract_details_form_num = 0

  $('#add_contract_details_form').click(
    function(event){
      event.preventDefault()
      contract_details_form_num += 1  
      console.log(contract_details_form_num)         
      let cloned_node=$("#contract_details_form").clone() 
        
      let formRegex = RegExp(`contract_details-(\\d){1}-`,'g')
      cloned_node.html(cloned_node.html().replace(formRegex, `contract_details-${contract_details_form_num}-`))
      cloned_node.appendTo("#contract_details_table")     
      
      $('#contract_details_table #id_contract_details-TOTAL_FORMS').attr('value', `${contract_details_form_num+1}`)
    }
  )
  
  $('#remove_contract_details_form').click(
    function(event){
      event.preventDefault()
      contract_details_form_num -= 1  
      const list = document.getElementById("contract_details_table");
      if (list.firstElementChild < list.lastElementChild){
        list.removeChild(list.lastElementChild);
        console.log()
      }
      
    }
  )

  $("#search_sample").keypress(function (e) { 
    if (e.keyCode == 13){
    $("#search-btn").click();
    }
  });


  $("#search-btn").click(function () { 
    if($("#search_sample").val())
      $.ajax({                       
      url: ajax_purchase_order_search,                   
      data: {
        'search_input': $("#search_sample").val()     
      },
      success: function (data) {   
        $("#lot_number_list").html(data); 
        console.log(data) 
      }
    });
  });