$("#id_accesory").change(function () {
    var accessoryId = $(this).val();  
    $.ajax({                       
      url: unitURL,      
      data: {
        'accessoryId': accessoryId   
      },
      success: function (data) {
        $("#id_unit").html(data);  
        }
    }); 
  });

$( document ).ready(function() {    
    $('select').select2();
});

function SweetModalCalculetor(e){
    e.preventDefault();

  }

$(document).ready(function(){
    $('#carton').hide()
    $('#consumption_calculator').change(function(){
        let selected_value = this.value
        if (selected_value == 'carton'){
            $('#exampleModal').modal('show');
            $('#carton_capacity').change(function(){
                let input_value= this.value
                let consumption_result=1/input_value
                console.log(consumption_result)
                document.getElementById("carton_consumption").value = consumption_result;
                $('#CartonDataInput').click(function(){
                    document.getElementById("id_consumption").value = consumption_result;
                });
                
            });
        }else if(selected_value == 'gumtepe'){
             $('#exampleModalGumtepe').modal('show');
                $('#gumtepe_carton_capacity,#actual_gumtepe_consumption') .change(function(){
                let input_gumtepe_carton_capacity= $('#gumtepe_carton_capacity').val()
                let input_actual_gumtepe_consumption= $('#actual_gumtepe_consumption').val()
                let gumtepe_consumption_result=input_actual_gumtepe_consumption/input_gumtepe_carton_capacity
                document.getElementById("gumtepe_consumption").value = gumtepe_consumption_result;
                $('#DataInput').click(function(){
                    document.getElementById("id_consumption").value = gumtepe_consumption_result;
                });
                
            });
        }
 
    });
        
    });