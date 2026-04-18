// Function to check button combinations and trigger actions
function checkButtons() {
  
    var gPressed = false;
    var fPressed = false;
    var aPressed = false;
    var wPressed = false;
    var ePressed = false;
    var pPressed = false;
  
    // Check which buttons are currently pressed
    document.addEventListener("keydown", function (event) {
     


      if (event.key === "g") {
        gPressed = true;
      } else if (event.key === "f") {
        fPressed = true;
      } else if (event.key === "a") {
        aPressed = true;
      } else if (event.key === "w") {
        wPressed = true;
      } else if (event.key === "e") {
        ePressed = true;
      } else if (event.key === "p") {
        pPressed = true;
      }
  
      // Check for combinations and trigger buttons
      if (fPressed) {
        document.getElementById("fabric").click();
        
      } else if (gPressed && aPressed) {
        document.getElementById("globalTrim").click();
      } else if (aPressed) {
        document.getElementById("trim").click();
      } else if (wPressed) {
        document.getElementById("wash").click();
      } else if (ePressed) {
        document.getElementById("embroidery").click();
      } else if (pPressed) {
        document.getElementById("print").click();
      }
    });
  
    // Reset flags when buttons are released
    document.addEventListener("keyup", function (event) {
      if (event.key === "g") {
        gPressed = false;
      } else if (event.key === "f") {
        fPressed = false;
      } else if (event.key === "a") {
        aPressed = false;
      } else if (event.key === "w") {
        wPressed = false;
      } else if (event.key === "e") {
        ePressed = false;
      } else if (event.key === "p") {
        pPressed = false;
      }
    });
  }



  
  // Call the checkButtons function when the document is ready
  document.addEventListener("DOMContentLoaded", function () {
  

    checkButtons();
  });
  
  document.addEventListener("DOMContentLoaded", function () {
    const firstRow = document.getElementById("row1");
    firstRow.classList.add("highlighted-row");
    setTimeout(() => {
      firstRow.classList.remove("highlighted-row");
    }, 5000);
  });
  
  document.addEventListener("DOMContentLoaded", function () {
    var targetDiv = document.getElementById(link);
    if (targetDiv) {
      window.location.hash = link;
      targetDiv.scrollIntoView({ behavior: "smooth" });
    }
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
  