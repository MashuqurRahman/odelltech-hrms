$("#search_budgets").keypress(function (e) {
  if (e.keyCode == 13) {
    $("#search-budget-btn").click();
  }
});

$("#search-budget-btn").click(function () {
  if ($("#search_budgets").val())
    $.ajax({
      url: ajax_search_url,

      data: {
        search_input: $("#search_budgets").val(),
      },

      success: function (data) {
        $("#budget").html(data);
      },
    });
  else location.href = ajax_search_url;
});

$(document).ready(function () {
  $("select").select2();
});

$("#id_mother_organization").change(function () {
  var mother_organizationId = $(this).val();
  $.ajax({
    url: load_sister_organization_url,

    data: {
      mother_organization: mother_organizationId,
    },
    success: function (data) {
      console.log(data);
      $("#id_sister_organization").html(data);
    },
  });
});

$("#id_style").change(function () {
  var styleId = $(this).val();
  console.log("Styel ID", $(this).val());
  $.ajax({
    url: load_purchase_order_url,
    data: {
      style: styleId,
    },
    success: function (data) {
      $("#id_purchase_order").html(data);
    },
  });
});

$(document).ready(function () {
  // $("select").select2();
  $("input").change(function () {
    let consumption = document.getElementById(this.id);
    
    let str = this.id;
    let matches = str.match(/(\d+)/);
    let multiplyid = Number(matches[0]) + 1;
    if (str.includes("access")) {

      let accesoryConsumptionID = "accessoryActualConsumption" + multiplyid;
      let actualConsumption = document.getElementById(accesoryConsumptionID);
      if(str.includes("consumption")){
        if (multiplyid==1){
          multiplyid=0
        }else{
          multiplyid=multiplyid-1
        }
        let wastageID = "id_access-" + multiplyid +'-wastage';
        let wastage = document.getElementById(wastageID);
        let total_consumption= quantity * consumption.value;
        actualConsumption.textContent =(total_consumption/100)*wastage.value + total_consumption;

      }else{
        if (multiplyid==1){
          multiplyid=0
        }else{
          multiplyid=multiplyid-1
        }
        let consumptionID = "id_access-" + multiplyid +'-consumption';
        let consumption_id = document.getElementById(consumptionID);
        let total_consumption= quantity * consumption_id.value;
        actualConsumption.textContent =(total_consumption/100)*consumption.value + total_consumption;
      }
    } else {
     
      let accesoryConsumptionID = "fabricActualConsumption" + multiplyid;
      let actualConsumption = document.getElementById(accesoryConsumptionID);
      if(str.includes("consumption")){
        if (multiplyid==1){
          multiplyid=0
        }else{
          multiplyid=multiplyid-1
        }
        let wastageID = "id_fabrics-" + multiplyid +'-wastage';
        let wastage = document.getElementById(wastageID);
        let total_consumption= quantity * consumption.value;
        actualConsumption.textContent =(total_consumption/100)*wastage.value + total_consumption;

      }else{
        if (multiplyid==1){
          multiplyid=0
        }else{
          multiplyid=multiplyid-1
        }
        let consumptionID = "id_fabrics-" + multiplyid +'-consumption';
        let consumption_id = document.getElementById(consumptionID);
        let total_consumption= quantity * consumption_id.value;
        actualConsumption.textContent =(total_consumption/100)*consumption.value + total_consumption;
      }
      
    }
  });
});

function SweetDelete(e, href) {
  e.preventDefault();
  var self = $(this);
  Swal.fire({
    title: "Are you sure?",
    text: "You won't be able to revert this!",
    icon: "warning",
    showCancelButton: true,
    confirmButtonColor: "#3085d6",
    cancelButtonColor: "#d33",
    confirmButtonText: "Yes, delete it!",
  }).then((result) => {
    if (result.isConfirmed) {
      Swal.fire("Deleted!", "Your file has been deleted.", "success");
      location.href = href;
    }
  });
}

$("#id_accesory").change(function () {
  var accessoryId = $(this).val();
  $.ajax({
    url: unitURL,
    data: {
      accessoryId: accessoryId,
    },
    success: function (data) {
      $("#id_unit").html(data);
      $("#id_costing_unit").html(data);
    },
  });
});

function SweetModalCalculetor(e) {
  e.preventDefault();
}

$(document).ready(function () {
  $("#carton").hide();
  $("#consumption_calculator").change(function () {
    let selected_value = this.value;
    if (selected_value == "carton") {
      $("#exampleModal").modal("show");
      $("#carton_capacity").change(function () {
        let input_value = this.value;
        let consumption_result = 1 / input_value;
        console.log(consumption_result);
        document.getElementById("carton_consumption").value =
          consumption_result;
        $("#CartonDataInput").click(function () {
          document.getElementById("id_consumption").value = consumption_result;
        });
      });
    } else if (selected_value == "gumtepe") {
      $("#exampleModalGumtepe").modal("show");
      $("#gumtepe_carton_capacity,#actual_gumtepe_consumption").change(
        function () {
          let input_gumtepe_carton_capacity = $(
            "#gumtepe_carton_capacity"
          ).val();
          let input_actual_gumtepe_consumption = $(
            "#actual_gumtepe_consumption"
          ).val();
          let gumtepe_consumption_result =
            input_actual_gumtepe_consumption / input_gumtepe_carton_capacity;
          document.getElementById("gumtepe_consumption").value =
            gumtepe_consumption_result;
          $("#DataInput").click(function () {
            document.getElementById("id_consumption").value =
              gumtepe_consumption_result;
          });
        }
      );
    }
  });
});


