$(document).ready(function() {
  // Add User button handler
  $('#create-regular-user').on('click', function() {
    $('#create-regular-user-form .modal-content').load(create, function() {
      $('#create-regular-user-form').modal('show');
    });
  });

  // Update handlers for different user types
  $('.update-superuser-user').on('click', function() {
    var url = $(this).data('form-url');
    $('#update-mother-organization-admin-modal-form .modal-content').load(url, function() {
      $('#update-mother-organization-admin-modal-form').modal('show');
    });
  });

  $('.update-mother-organization-user').on('click', function() {
    var url = $(this).data('form-url');
    $('#update-mother-organization-admin-modal-form .modal-content').load(url, function() {
      $('#update-mother-organization-admin-modal-form').modal('show');
    });
  });

  $('.update-sister-organization-user').on('click', function() {
    var url = $(this).data('form-url');
    $('#update-mother-organization-admin-modal-form .modal-content').load(url, function() {
      $('#update-mother-organization-admin-modal-form').modal('show');
    });
  });

  $('.update-branch-user').on('click', function() {
    var url = $(this).data('form-url');
    $('#update-mother-organization-admin-modal-form .modal-content').load(url, function() {
      $('#update-mother-organization-admin-modal-form').modal('show');
    });
  });
});
