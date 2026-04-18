$( document ).ready(function() {    
    $('select').select2();
});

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

let lot_number_form_num = 0

  $('#add_lot_number_form').click(
    function(event){
      event.preventDefault()
      lot_number_form_num += 1  
      console.log(lot_number_form_num)         
      let cloned_node=$("#lot_number_form").clone() 
        
      let formRegex = RegExp(`form-(\\d){1}-`,'g')
      cloned_node.html(cloned_node.html().replace(formRegex, `form-${lot_number_form_num}-`))
      cloned_node.appendTo("#lot_number_table")     
      
      $('#lot_number_table #id_form-TOTAL_FORMS').attr('value', `${lot_number_form_num+1}`)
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

  