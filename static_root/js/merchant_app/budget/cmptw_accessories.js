$( document ).ready(function() {    
    $('select').select2();
});
unit_data = 0
$("#id_accessory").change(function () { 
    console.log("Data is Called")
    
    accessoryId = $("#id_accessory").val()
        $.ajax({                       
        url: accessory_unit_load_ajax,                   
        data: {
        'accessoryId': accessoryId     
        },
        success: function (data) {   
        $("#id_costing_unit").html(data); 
        console.log(data) 
        unit_data=data

        $("[id*='-unit']").each(function() {
            // Your code here, such as accessing the element or performing actions
                $(this).html(unit_data); // Example: Output the ID of each matched element
                console.log("Unit ID Caught")
        });

       
    }
});
});

let lot_number_form_num = 0
$( document ).ready(function() {    
        $(`#id_form-${lot_number_form_num}-style`).select2()

 });

// $('#add_lot_number_form').click(
//     function(event){
//       event.preventDefault()
//       $(`#id_form-${lot_number_form_num}-style`).select2('destroy')
//       $(`#id_form-${lot_number_form_num}-unit`).select2('destroy')


//       lot_number_form_num += 1  
//       console.log(lot_number_form_num)         
//       let cloned_node=$("#lot_number_form").clone() 
        
//       let formRegex = RegExp(`form-(\\d){1}-`,'g')
//       cloned_node.html(cloned_node.html().replace(formRegex, `form-${lot_number_form_num}-`))
//       cloned_node.appendTo("#lot_number_table")     
      
//       $('#lot_number_table #id_form-TOTAL_FORMS').attr('value', `${lot_number_form_num+1}`)
//       id = `#id_form-${lot_number_form_num}-style`


//       $(`#id_form-${lot_number_form_num}-style`).select2()
  
//       $(`#id_form-${lot_number_form_num}-unit`).select2()
//       console.log(lot_number_form_num, id)


//       $("[id*='-unit']").each(function() {
//         // Your code here, such as accessing the element or performing actions
//             $(this).html(unit_data); // Example: Output the ID of each matched element
//     });
      
//     }
//   )
  

$('#add_lot_number_form').click(
  function(event){
    event.preventDefault()
    $(`#id_form-${lot_number_form_num}-style`).select2('destroy')
    $(`#id_form-${lot_number_form_num}-unit`).select2('destroy')


    lot_number_form_num += 1  
    console.log(lot_number_form_num)         
    let cloned_node=$("#lot_number_form").clone() 
      
    let formRegex = RegExp(`form-(\\d){1}-`,'g')
    cloned_node.html(cloned_node.html().replace(formRegex, `form-${lot_number_form_num}-`))
    cloned_node.appendTo("#lot_number_table")     
    
    $('#lot_number_table #id_form-TOTAL_FORMS').attr('value', `${lot_number_form_num+1}`)
    id = `#id_form-${lot_number_form_num}-style`


    $(`#id_form-${lot_number_form_num}-style`).select2()

    $(`#id_form-${lot_number_form_num}-unit`).select2()
    console.log(lot_number_form_num, id)
    
  }
)






  $('#remove_lot_number_form').click(
    function(event){
      event.preventDefault()
      lot_number_form_num -= 1  
      const list = document.getElementById("lot_number_table");
      if (list.firstElementChild < list.lastElementChild){
        list.removeChild(list.lastElementChild);
        console.log()
      }
      
    }
  )