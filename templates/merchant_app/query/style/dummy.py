.form-control:focus {
    border-color: #dc3545;
    outline: 0;
    box-shadow: inherit;
  }
  
  .form-control {
      display: block;
      width: 100%;
      padding: 0.53rem 0.2rem;
      font-size: 13px;
      font-weight: normal;
      font-family: Arial, Helvetica, sans-serif;
      line-height: 1.5;
      color: #000000;
      background-color: #fff;
      background-clip: padding-box;
      border: 1px solid #ffffff;
      -webkit-appearance: none;
      -moz-appearance: none;
      appearance: none;
      border-radius: 0rem;
      transition: border-color 0.15s ease-in-out, box-shadow 0.15s ease-in-out;
      text-decoration-skip-ink: none;
  }
  
  .row>* {
      
      max-width: 100%;
      /* padding-right: calc(var(--bs-gutter-x)* .1);/
      padding-left: calc(var(--bs-gutter-x)* .1); */
      
      margin-top: var(--bs-gutter-y);
  }
  .select2-container .select2-selection--single {
      height: 100% !important;
      border-radius: 0rem !important;
      border-color: #ffffff !important;
    
  
  
  }
  
  .select2-container .select2-selection--single .select2-selection__rendered {
      display: block;
      
      overflow: hidden;
      text-overflow: ellipsis;
      white-space: nowrap;
      font-size: 13px !important;
      border-radius: 0rem !important;
      border-color: #ffffff !important;
      
  }
  
  
  
  .select2-selection__arrow {
      height: 100%;
      position: absolute;
      top: 0;
      right: 0;
      width: 0px !important;
      background: #c2d696 !important;
      border-top-right-radius: 0px !important;
      border-bottom-right-radius: 0px !important;
    }
    .select2-container--open .select2-dropdown {
      width: auto !important; /* Allow the dropdown to expand */
      min-width: 100%; /* Ensure it takes full width */
    } 
  
    .fixed-width-select {
      width: 100%; /* Make the select fill the column */
      overflow: hidden;
      white-space: nowrap; /* Prevent text wrapping */
      text-overflow: ellipsis; /* Add ellipsis for long text */
    }
  
  
    .fixed-width-select option {
      display: block;
      white-space: nowrap;
    }
    
    .btnn{
        text-align: right;
    }
    
    
  .right{
  text-align: right !important;
  }
  .rowhight{
  height:5px !important;
  }
  .highlighted-row {
          background-color: yellow !important; /* Replace with your desired background color */
          /* Add any other CSS properties you want to apply to the highlighted row */
      }
  
  
  table, th, td {
      border: 1px solid #d3ced2;
      border-collapse: collapse;
      
      }
  table{
      width:100%;
      table-layout: fixed;
  }
  /* th, td{
      
      
  }  */
  
  .td50{
      width:50%;
      margin-left: 2px !important;
  }
  
  tr{
      line-height: 40px !important;
  }
  
  .image-preview {
          display: flex;
          flex-direction: column;
          align-items: center;
      }
  #preview {
      max-width: 97%;
      max-height: 300px;
      margin-top: 20px;
      border: 1px solid #ccc;
  }
  
  .required::after {
          content: " *";
          color: red;
     
      }
  
  .bg-pink{
      background-color: #fbd4b4 !important;
  }
  
  .table-title {
      padding: 1px 1px !important;
      border-bottom: 1px solid #ebedf2;
      position: relative;
  }
  .table-header {
      padding: 0px;
  }
  
  
  .fixed-width-column {
      width: 200px; /* Fixed column width */
      min-width: 200px;
      max-width: 200px;
    }
  
  
    
  
     
  </style>






  {% block JS %}

<script>
    let unitURL = "{% url 'merchant_accessory_material_unit_load' %}"
</script>
<script>
    $(document).ready(function () {
        $(".select2").select2({ width: 'resolve', })
        $('.select2').on('select2:open', function () {
            let dropdown = $('.select2-dropdown');
            dropdown.css('width', 'auto'); // Expand the dropdown width
            dropdown.css('min-width', $(this).closest('td').width()); // Match the table column width
            });
        
        $('.select2').on('select2:close', function () {
                        // Optional: Reset dropdown styles if needed
        });

    })

    function updateTotal() {
        const rows = document.querySelectorAll("tr");
        rows.forEach(row => {
            const consumptionInput = row.querySelector(".consumption");
            const wastageInput = row.querySelector(".wastage");
            const totalUsagsInput = row.querySelector(".total_usages");
            const totalCostInput = row.querySelector(".total_cost");
            const costPerUnitInput = row.querySelector(".cost_per_unit");
            
            

            if (consumptionInput && wastageInput && totalUsagsInput && totalCostInput && costPerUnitInput) {
                const calculateTotal = () => {
                    const consumption = parseFloat(consumptionInput.value);
                    const wastage = parseFloat(wastageInput.value);
                    const usages = (consumption+(consumption*wastage)/100)
                    totalUsagsInput.value = usages.toFixed(5); // Update total
                    const cost_per_unit = parseFloat(costPerUnitInput.value)
                    const total_cost =(usages*cost_per_unit)
                    totalCostInput.value = total_cost.toFixed(5);
                    grandTotalCost = grandTotalCost+total_cost
                    
                };

                // Add event listeners to quantity and price inputs
                consumptionInput.addEventListener("input", calculateTotal);
                wastageInput.addEventListener("input", calculateTotal);
                costPerUnitInput.addEventListener("input", calculateTotal);
              
            }
        });
        
    }

    // Initialize the dynamic total update
    document.addEventListener("DOMContentLoaded", updateTotal);
    



</script>


<script>
    $(document).ready(function () {
        
        updateTotal()

       

        function updateFabricTotalForms() {
            let totalForms = $('#fabric-table tbody #fabric_form').length; // Count the current rows
            $('#id_fabric_material_formset-TOTAL_FORMS').val(totalForms); // Update the TOTAL_FORMS hidden field
         }


        let formIdx = `{{ fabric_material_formset.total_form_count|default:0 }}`;

        $('#fabric_add_row').click(function () {
            event.preventDefault()
          
            let newRow = $('#fabric-table tbody #fabric_form:last').clone();

            newRow.find('.select2').each(function () {
                $(this).next('.select2-container').remove(); // Remove the Select2 container
                $(this).removeClass('select2-hidden-accessible'); // Reset the select element
            });
            
            newRow.find(':input').each(function () {
                let name = $(this).attr('name').replace(/-\d+-/, `-${formIdx}-`);
                let id = $(this).attr('id').replace(/-\d+-/, `-${formIdx}-`);

                $(this).attr({'name': name, 'id': id}).val('');

                
                
            });

            
           

            $('#fabric-table tbody').append(newRow);

            newRow.find('.select2').select2({ width: 'resolve',});

            $('.select2').on('select2:open', function () {
            let dropdown = $('.select2-dropdown');
            dropdown.css('width', 'auto'); // Expand the dropdown width
            dropdown.css('min-width', $(this).closest('td').width()); // Match the table column width
            });
        
        $('.select2').on('select2:close', function () {
                        // Optional: Reset dropdown styles if needed
        });

            formIdx++;

            let firstTd = newRow.find('td:first');
            firstTd.text(formIdx)

            updateTotal()
            updateFabricTotalForms();
        });

        // Remove a row

        $('#fabric_remove_row').click(function () {
            event.preventDefault()
            if ($('#fabric-table tbody #fabric_form').length > 1) {
                $('#fabric-table tbody #fabric_form:last').remove(); // Remove the last row
                updateFabricTotalForms(); // Update TOTAL_FORMS
                formIdx--;
            } else {
                alert("At least one form must remain."); // Optional: Notify the user
            }
    });
        


    });
</script>



<script>
    $(document).ready(function () {
        
        // updateTotal()


             $(document).on('select2:select', 'select', function(event) {
                    const id = event.target.id; // Get the id of the select element
                    const value = $(this).val(); // Get the selected value
                    console.log(`ID: ${id}, New Value: ${value}`);

                    if (id.includes("id_accessory_material_formset") && id.includes("-accesory"))  {
                    console.log("Match found!"); // Outputs: Match found! if any element with matching id exists
                    const parts = id.split("-");
                    form_number_id = parts[1]
                    ajax_id_accessory = `#${id}`
                    console.log(ajax_id_accessory)

                    
                    console.log("Test")
                    var accessoryId = $(this).val();  
                    $.ajax({                       
                    url: unitURL,      
                    data: {
                        'accessoryId': accessoryId   
                    },
                    success: function (data) {
                        console.log(data)

                        $(`#id_accessory_material_formset-${form_number_id}-unit`).html(data);  
                        }
                    }); 
              



                }


                
                 
            }
        );

       

        function updateAccessoryTotalForms() {
            let totalForms = $('#accessory-table tbody #accessory_form').length; // Count the current rows
            $('#id_accessory_material_formset-TOTAL_FORMS').val(totalForms); // Update the TOTAL_FORMS hidden field
         }


        let accformIdx = `{{ accessory_material_formset.total_form_count|default:0 }}`;

        $('#accessory_add_row').click(function () {
            event.preventDefault()
          
            let newRow = $('#accessory-table tbody #accessory_form:last').clone();

            newRow.find('.select2').each(function () {
                $(this).next('.select2-container').remove(); // Remove the Select2 container
                $(this).removeClass('select2-hidden-accessible'); // Reset the select element
            });
            
            newRow.find(':input').each(function () {
                let name = $(this).attr('name').replace(/-\d+-/, `-${accformIdx}-`);
                let id = $(this).attr('id').replace(/-\d+-/, `-${accformIdx}-`);

                $(this).attr({'name': name, 'id': id}).val('');

                
                
            });

            
           

            $('#accessory-table tbody').append(newRow);

            newRow.find('.select2').select2({ width: 'resolve',});

            $('.select2').on('select2:open', function () {
            let dropdown = $('.select2-dropdown');
            dropdown.css('width', 'auto'); // Expand the dropdown width
            dropdown.css('min-width', $(this).closest('td').width()); // Match the table column width
            });
        
        $('.select2').on('select2:close', function () {
                        // Optional: Reset dropdown styles if needed
        });

                accformIdx++;

            let firstTd = newRow.find('td:first');
            firstTd.text(accformIdx)

            updateTotal()
            updateAccessoryTotalForms();
        });

        // Remove a row

        $('#accessory_remove_row').click(function () {
            event.preventDefault()
            if ($('#accessory-table tbody #accessory_form').length > 1) {
                $('#accessory-table tbody #accessory_form:last').remove(); // Remove the last row
                updateAccessoryTotalForms(); // Update TOTAL_FORMS
                accformIdx--;
            } else {
                alert("At least one form must remain."); // Optional: Notify the user
            }
    });
        


    });
</script>



    <script>




        const imageInput = document.getElementById('imageInput');
        const preview = document.getElementById('preview');

        imageInput.addEventListener('change', function (event) {
            const file = event.target.files[0];

            if (file) {
                const reader = new FileReader();

                reader.onload = function (e) {
                    preview.src = e.target.result;
                    preview.style.display = 'block';
                };

                reader.readAsDataURL(file);
            } else {
                preview.src = '';
                preview.style.display = 'none';
            }
        });






        

    </script>
{% endblock JS %}