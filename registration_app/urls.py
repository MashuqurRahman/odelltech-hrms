
from django.urls import path,include
from django.contrib.auth import views as auth_views
from .views import user_views, reset_password_views

user_patterns =[
    path('index/', user_views.regular_user_index_view, name = 'user_index'),
    path('mother-admin-index/', user_views.mother_admin_index_view, name = 'mother_admin_user_index'),
    path('sister-admin-index/', user_views.sister_admin_index_view, name = 'sister_admin_user_index'),
    path('branch-admin-index/', user_views.branch_admin_index_view, name = 'branch_admin_user_index'),
    
    path('create/', user_views.user_create_view.as_view(), name = 'user_create'),
    path('mother-organization/create/', user_views.mother_organization_admin_create_view.as_view(), name = 'mother_organization_admin_create'),
    path('sister-organization/create/', user_views.sister_organization_admin_create_view.as_view(), name = 'sister_organization_admin_create'),
    path('branch-organization/create/', user_views.branch_organization_admin_create_view.as_view(), name = 'branch_organization_admin_create'),

    path('update/<int:pk>', user_views.user_update_view.as_view(), name = 'user_update'),
    path('super-admin/<int:pk>', user_views.super_admin_update_view.as_view(), name = 'super_admin_update'),
    path('mother-organization/update/<int:pk>', user_views.mother_organization_admin_update_view.as_view(), name = 'mother-organization-admin-update'),
    path('sister-organization/update/<int:pk>', user_views.sister_organization_admin_update_view.as_view(), name = 'sister-organization-admin-update'),
    path('branch-organization/update/<int:pk>', user_views.branch_organization_admin_update_view.as_view(), name = 'branch-organization-admin-update'),
    
    
    path('mother-admin/delete/<int:pk>', user_views.mother_admin_delete_view, name = 'delete-mother-admin'),
    path('sister-admin/delete/<int:pk>', user_views.sister_admin_delete_view, name = 'delete-sister-admin'),
    path('branch-admin/delete/<int:pk>', user_views.branch_admin_delete_view, name = 'delete-branch-admin'),
    path('regular-user/delete/<int:pk>', user_views.regular_user_delete_view, name = 'delete-regular-user'),
    
    
    
    path('delete/<int:pk>', user_views.user_delete_view, name = 'user_delete'),
    path('change-password/', user_views.change_password,name = 'change_password'),

    path('load-sister-organization', user_views.sister_orgazitaion_load, name='sister-organization-load'),
    path('load-branch-organization', user_views.branch_orgazitaion_load, name='load-branch-organization'),

    path('create/load-sister-organization', user_views.create_sister_orgazitaion_load, name='create-sister-organization-load'),
    path('create/load-branch-organization', user_views.create_branch_orgazitaion_load, name='create-load-branch-organization'),
    
    path('user-mode-change', user_views.user_mode_crate_views , name = 'user-mode-create'),
    path('user-mode-change-index', user_views.user_mode_index_views , name = 'user-mode-index'),
    path('user-mode-update/<int:id>', user_views.user_mode_update_view , name = 'user-mode-update'),
    path('user-mode-delete/<int:pk>', user_views.user_mode_delete_view , name = 'user-mode-delete'),
    path('management-user-create/', user_views.management_user_create_views , name = 'management-user-create-merchnat'),
    path('management-user-index/', user_views.management_user_index_views , name = 'management-user-index-merchnat'),
    path('management-user-delete/<int:pk>', user_views.management_user_delete_view , name = 'management-user-delete-merchnat'),
    path('management-user-update/<int:pk>', user_views.management_user_update_views , name = 'management-user-update-merchnat'),
    path('special-user-create/', user_views.special_user_create_view , name = 'create-user-special'),
    path('special-user-index/', user_views.special_user_index_views , name = 'index-user-special'),
    path('special-user-delete/<int:pk>', user_views.special_user_delete_view , name = 'delete-special-user'),
    path('special-user-update/<int:pk>', user_views.special_user_update_views , name = 'update-special-user'),
    path('special-user-role/', user_views.hr_special_user_create_view , name = 'role-index-user-special'),
    path('special-user-role/create/', user_views.hr_special_user_role_change_view , name = 'role-create-user-special'),

    # path('ajax-search', user_views.search_designation_view , name = 'ajax_search_designation'),
   
]



# designation_permission_pattern =[
#     path('index/', permission_views.designation_permission_index_view, name = 'designation_permission_index'),
#     path('create/', permission_views.designation_permission_create_view, name = 'designation_permission_create'),
#     # path('update/<int:pk>', permission_views.user_update_view.as_view(), name = 'user_update'),
#     path('delete/<int:pk>', permission_views.designation_permission_delete_view, name = 'designation_permission_delete'),
#     path('load-designation/', permission_views.load_designation, name='load-designation')  
    

#     # path('ajax-search', user_views.search_designation_view , name = 'ajax_search_designation'),
   
# ]

# user_permission_pattern =[
#     path('index/', permission_views.user_permission_index_view, name = 'user_permission_index'),
#     path('create/', permission_views.user_permission_create_view, name = 'user_permission_create'),
#     # # path('update/<int:pk>', permission_views.user_update_view.as_view(), name = 'user_update'),
#     path('delete/<int:pk>', permission_views.user_permission_delete_view, name = 'user_permission_delete'),
#     path('load-designation/', permission_views.load_designation, name='load-designation'),
     
    

#     # path('ajax-search', user_views.search_designation_view , name = 'ajax_search_designation'),
   
# ]


urlpatterns = [

    path('user/', include(user_patterns)),
    # path('designation/permission/', include(designation_permission_pattern)),
    # path('user/permission/', include(user_permission_pattern)),
    path('login/', auth_views.LoginView.as_view(template_name='registration_app/login/login.html'), name = 'login' ),
    path('logout/', auth_views.LogoutView.as_view(), name = 'logout'),
    # path('password-reset/', reset_password, name = 'reset_password'),
    path("password_reset", reset_password_views.password_reset_request, name="password_reset"),
    path('password_reset/done/', auth_views.PasswordResetDoneView.as_view(template_name='registration_app/resert_password/password_reset_done.html'), name='password_reset_done'),
    path('reset/<uidb64>/<token>/', auth_views.PasswordResetConfirmView.as_view(template_name="registration_app/resert_password/password_reset_confirm.html"), name='password_reset_confirm'),
    path('reset/done/', auth_views.PasswordResetCompleteView.as_view(template_name='registration_app/resert_password/password_reset_complete.html'), name='password_reset_complete'),
]
