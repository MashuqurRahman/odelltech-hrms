$(document).ready(function() {
    $("#id_style").select2({
        
    });

    $("#id_item").select2({
        
    });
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

  $('#addMaterialForm').click(
    function(event){
      event.preventDefault()
      lot_number_form_num += 1  
      console.log(lot_number_form_num)         
      let cloned_node=$("#materialForm").clone()
      let formRegex = RegExp(`form-(\\d){1}-`,'g')
      cloned_node.html(cloned_node.html().replace(formRegex, `form-${lot_number_form_num}-`))
      cloned_node.appendTo("#materialTable")     
      
      $('#materialTable #id_form-TOTAL_FORMS').attr('value', `${lot_number_form_num+1}`)
    }
  )
  
  $('#removeMaterialForm').click(
    function(event){
      event.preventDefault()
      const list = document.getElementById("materialTable");
      if (list.firstElementChild < list.lastElementChild){
        list.removeChild(list.lastElementChild);
      }
      
    }
  )

  $("#id_style").change(function () {
    var styleId = $(this).val();
    $.ajax({
      url: fabricItemLoadURL,
      data: {
        style: styleId,
      },
      success: function (data) {
        $("#id_item").html(data);
      },
    });
  });

  $("#id_style").change(function () {
    var styleId = $(this).val();
    $.ajax({
      url: accessoryItemLoadURL,
      data: {
        style: styleId,
      },
      success: function (data) {
        $("#id_item").html(data);
      },
    });
  });