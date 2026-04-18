jQuery(document).ready(function(){


  // loader
  setTimeout(function(){ 
  $('.loaders').fadeOut(); }, 200);


  

  //mobile menu
  $(".mob").click(function(){
    $(".menu-area").addClass("mobile");

    return false;
  });


  $(".closes").click(function(){
    $(".menu-area").removeClass("mobile");

    return false;
  });


  $('.menu > ul > li > a').click(function(){
      $('.menu > ul > li > a').removeClass("active");
      $(this).addClass("active");
  });

  $('.sub-menu > li > a').click(function(){
      $('.sub-menu > li > a').removeClass("subActive");
      $(this).addClass("subActive");

  });




  $(".menuwidth").click(function(){
    $(".menu-area").toggleClass("menu-full");
    $(".hide-item").toggleClass("show-item");
    $(".small-logo").toggleClass("show-logo");
    $(".main-contents").toggleClass("menu-full-body");

  });

  //submenu
  $('nav > ul > li > a').on('click', function(e) {
    e.stopPropagation();
    $('nav ul ul').slideUp();
    $(this).next().is(":visible") || $(this).next().slideDown();
  });

  $('.sub-menu > li > a').on('click', function(e) {
    e.stopPropagation();
    $('.sub-menu ul').slideUp();
    $(this).next().is(":visible") || $(this).next().slideDown();
  });



  $(".select2").select2({
      tags: true
  });

  $('#employee-single-month-attendance-report').click(function() {
    $('#single_employee_month_report').print();
    return false;
  });

  $('#employee-movement-report').click(function() {
    $('#movement-report').print();
    return false;
  });
  
  $('#employee-leave-audit-report-pdf').click(function() {
    $('#leave-audit-report-pdf').print();
    return false;
  });
  
  $('#employee-leave-balance-report-pdf-button').click(function() {
    $('#employee-leave-balance-report-table-pdf').print();
    return false;
  });

  $('#employee-late-summary-report-pdf-button').click(function() {
    $('#employee-late-summary-report-table-pdf').print();
    return false;
  });

  $('#employee-list-report-pdf-button').click(function() {
    $('#employee-list-report-table-pdf').print();
    return false;
  });

  $('#employee-attendance-report-pdf-button').click(function() {
    $('#employee-attendance-report-table-pdf').print();
    return false;
  });

  $('#employee-attendance-general-report-pdf-button').click(function() {
    $('#employee-attendance-general-report-table-pdf').print();
    return false;
  });
  
});
