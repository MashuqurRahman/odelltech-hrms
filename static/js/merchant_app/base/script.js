$(document).on('select2:open', () => {

    document.querySelector('.select2-search__field').focus();
});

$(document).ready(function() {
    $('form:first *:input[type!=hidden]:first').focus();

});