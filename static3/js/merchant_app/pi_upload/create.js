document.addEventListener("DOMContentLoaded", function () {
    const form = document.getElementById("piForm");
    const fileInput = document.getElementById("id_file");

    if (form && fileInput) {
        form.addEventListener("submit", function (e) {
            if (!fileInput.files.length) {
                e.preventDefault();
                alert("Please select at least one file!!!");
                fileInput.focus();
            }
        });
    }
});