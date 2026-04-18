
  

  $(document).ready(function() {
    $("#id_mother_organization_update_super_admin_list").select2({
      dropdownParent: $("#update-sister-organization-admin-modal-form")
    });
    $("#id_sister_organization_update_super_admin_list").select2({
        dropdownParent: $("#update-sister-organization-admin-modal-form")
      });
  });