jQuery(document).ready(function(){
    $('#employee-attendance-general-report-pdf-button').click(function() {
        console.log('Clicked pdf');
        $('#employee-attendance-general-report-table-pdf').print();
        
        return false;
    });
});



