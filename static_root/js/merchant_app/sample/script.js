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
  
  // let sizeScaleNumber = 0;
  
  // $("#add_size_scale_form").click(function (event) {
  //   event.preventDefault();
  //   sizeScaleNumber += 1;
  //   let cloned_node = $("#sizeScaleForm").clone();
  //   let formRegex = RegExp(`size_scale_formset-(\\d){1}-`, "g");
  //   cloned_node.html(
  //     cloned_node.html().replace(formRegex, `size_scale_formset-${sizeScaleNumber}-`)
  //   );
  //   cloned_node.appendTo("#size_scale_table");
  
  //   $("#size_scale_table #id_size_scale_formset-TOTAL_FORMS").attr(
  //     "value",
  //     `${sizeScaleNumber + 1}`
  //   );
  // });
  
  // $("#remove_size_scale_form").click(function (event) {
  //   event.preventDefault();
  //   const list = document.getElementById("size_scale_table");
  //   if (list.firstElementChild < list.lastElementChild) {
  //     list.removeChild(list.lastElementChild);
  //   }
  // });
  

  
  // $(document).ready(function () {
  //   $("select").select2();
  // });
  
  $("#id_style").change(function () {
    var styleID = $(this).val();
    $.ajax({
      url: formLoadUrl,
      data: {
        styleID: styleID,
      },
      success: function (data) {
        
        $("#formLoad").html(data);
      },
    });
  });
  