
from django.urls import path,include
from .views import organization_views,f_nd_b_user_views

# support_views


organization_patterns = [
    
    path('index/', organization_views.organization_index_view, name = 'organization-index'),
    path('create/', organization_views.organization_create_view, name = 'organization-create'),
    path('update/<int:id>', organization_views.organization_update_view, name = 'organization-update'),
    path('delete/<int:pk>', organization_views.organization_delete_view, name = 'organization-delete'),
    path('organization-search', organization_views.search_organization_view , name = 'organization_search'),
]


sister_organization_patterns = [
    
    path('index/', organization_views.sister_organization_index_view, name = 'sister-organization-index'),
    path('create/', organization_views.sister_organization_create_view, name = 'sister-organization-create'),
    path('update/<int:id>', organization_views.sister_organization_update_view, name = 'sister-organization-update'),
    path('delete/<int:pk>', organization_views.sister_organization_delete_view, name = 'sister-organization-delete'),
    path('sister-organization-search', organization_views.search_sister_organization_view , name = 'sister-organization_search'),
    
    path('ajax-sister_orgazitaion', organization_views.sister_orgazitaion_load, name = 'ajax-sister-orgazitaion-load'),
]
branch_organization_patterns = [
    
    path('index/', organization_views.branch_organization_index_view, name = 'branch-organization-index'),
    path('create/', organization_views.branch_organization_create_view, name = 'branch-organization-create'),
    path('update/<int:id>', organization_views.branch_organization_update_view, name = 'branch-organization-update'),
    path('delete/<int:pk>', organization_views.branch_organization_delete_view, name = 'branch-organization-delete'),
    path('sister-organization-search', organization_views.search_branch_organization_view, name = 'branch-organization_search'),
    path('ajax-branch', organization_views.branchs_load, name = 'ajax-branch-load'),
    
]
department_organization_patterns = [
    
    path('index/', organization_views.Departments_index_view, name = 'account-department-index'),
    path('create/', organization_views.Departments_create_view, name = 'account-department-create'),
    path('update/<int:id>', organization_views.Department_update_view, name = 'account-department-update'),
    path('delete/<int:pk>', organization_views.Department_delete_view, name = 'account-delete-department'),
    path('depat-organization-search', organization_views.search_Department_organization_view , name = 'dept-organization_search'),
    path('ajax-department', organization_views.department_load, name = 'ajax-department-load'),
    
]
account_user_patterns = [
    
    path('index/', organization_views.account_user_index_view, name = 'account-user-index'),
    path('create/', organization_views.account_user_create_view, name = 'account-user-create'),
    path('update/<int:id>', organization_views.account_user_update_view, name = 'account-user-update'),
    path('delete/<int:pk>', organization_views.account_user_delete_view, name = 'account-user-delete'),
    path('account-user-search', organization_views.search_account_user_view , name = 'account-user-search'),
    # path('ajax-department', organization_views.department_load, name = 'ajax-department-load'),
    
]
f_nd_b_mother_user_patterns = [
    
    path('index/', f_nd_b_user_views.f_nd_b_mother_user_index_view, name = 'f-nd-b-mother-user-index'),
    path('create/', f_nd_b_user_views.f_nd_b_mother_user_create_view, name = 'f-nd-b-mother-user-create'),
    path('update/<int:id>', f_nd_b_user_views.f_nd_b_mother_user_update_view, name = 'f-nd-b-mother-user-update'),
    path('delete/<int:pk>', f_nd_b_user_views.f_nd_b_mother_user_delete_view, name = 'f-nd-b-mother-user-delete'),
    path('search/', f_nd_b_user_views.search_mother_user_view , name = 'f-nd-b-mother-user-search')
    
]

f_nd_b_sister_user_patterns = [
    
    path('index/', f_nd_b_user_views.f_nd_b_sister_user_index_view, name = 'f-nd-b-sister-user-index'),
    path('create/', f_nd_b_user_views.f_nd_b_sister_user_create_view, name = 'f-nd-b-sister-user-create'),
    path('update/<int:id>', f_nd_b_user_views.f_nd_b_sister_user_update_view, name = 'f-nd-b-sister-user-update'),
    path('delete/<int:pk>', f_nd_b_user_views.f_nd_b_sister_user_delete_view, name = 'f-nd-b-sister-user-delete'),
    path('search/',f_nd_b_user_views.search_sister_user_view , name = 'f-nd-b-sister-user-search')
]

f_nd_b_branch_user_patterns = [
    
    path('index/', f_nd_b_user_views.f_nd_b_branch_user_index_view, name = 'f-nd-b-branch-user-index'),
    path('create/', f_nd_b_user_views.f_nd_b_branch_user_create_view, name = 'f-nd-b-branch-user-create'),
    path('update/<int:id>', f_nd_b_user_views.f_nd_b_branch_user_update_view, name = 'f-nd-b-branch-user-update'),
    path('delete/<int:pk>', f_nd_b_user_views.f_nd_b_branch_user_delete_view, name = 'f-nd-b-branch-user-delete'),
    path('search/',f_nd_b_user_views.search_branch_user_view , name = 'f-nd-b-branch-user-search')
]

f_nd_b_department_user_patterns = [
    path('index/', f_nd_b_user_views.f_nd_b_department_user_index_view, name='f_nd_b_dept_user_index'),
    path('create/', f_nd_b_user_views.f_nd_b_department_user_create_view, name='f_nd_b_dept_user_create'),
    path('update/<int:pk>/', f_nd_b_user_views.f_nd_b_department_user_update_view, name='f_nd_b_dept_user_update'),
    path('delete/<int:pk>/', f_nd_b_user_views.f_nd_b_department_user_delete_view, name='f_nd_b_dept_user_delete'),

    path('ajax_department_user/search/', f_nd_b_user_views.ajax_department_user_search, name='ajax_department_user_search'),
]

f_nd_b_regular_user_patterns = [
    
    path('index/', f_nd_b_user_views.f_nd_b_regular_user_index_view, name = 'f-nd-b-regular-user-index'),
    path('create/', f_nd_b_user_views.f_nd_b_regular_user_create_view, name = 'f-nd-b-regular-user-create'),
    path('update/<int:id>', f_nd_b_user_views.f_nd_b_regular_user_update_view, name = 'f-nd-b-regular-user-update'),
    path('delete/<int:pk>', f_nd_b_user_views.f_nd_b_regular_user_delete_view, name = 'f-nd-b-regular-user-delete'),
    path('search/',f_nd_b_user_views.search_regular_user_view , name = 'f-nd-b-regular-user-search')
]

bank_patterns = [
    
    path('index/', organization_views.bank_index_view, name = 'bank-index'),
    path('create/', organization_views.bank_create_view, name = 'bank-create'),
    path('update/<int:id>', organization_views.bank_update_view, name = 'bank-update'),
    path('delete/<int:pk>', organization_views.bank_delete_view, name = 'bank-delete'),
    path('search/',organization_views.search_bank_view , name = 'bank-search'),
    path('branch/index/', organization_views.bank_branch_index_view, name = 'branch-bank-index'),
    path('branch/create/', organization_views.bank_branch_create_view, name = 'branch-bank-create'),
    path('branch/update/<int:id>', organization_views.bank_branch_update_view, name = 'branch-bank-update'),
    path('branch/delete/<int:pk>', organization_views.bank_branch_delete_view, name = 'branch-bank-delete'),
    path('branch/search/',organization_views.search_bank_branch_view , name = 'branch-bank-search'),



]


urlpatterns = [
    path('organization/', include(organization_patterns)),
    path('sister_organization/', include(sister_organization_patterns)),
    path('branch/', include(branch_organization_patterns)),
    path('department/', include(department_organization_patterns)),
    path('account-user/', include(account_user_patterns)),
    path('f_nd_b/mother/',include(f_nd_b_mother_user_patterns)),
    path('f_nd_b/sister/',include(f_nd_b_sister_user_patterns)),
    path('f_nd_b/branch/',include(f_nd_b_branch_user_patterns)),
    path('f_nd_b/department/',include(f_nd_b_department_user_patterns)),
    path('f_nd_b/regular/',include(f_nd_b_regular_user_patterns)),
    path('bank/',include(bank_patterns)),
   
]
