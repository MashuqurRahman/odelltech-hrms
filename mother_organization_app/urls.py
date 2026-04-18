
from django.urls import path,include
from .views import mother_organization_views,sister_organization_views,branch_views,combined_branch_views

mother_organization_patterns = [
    
    path('index/', mother_organization_views.mother_organization_index_view, name = 'mother_organization_index'),
    path('create/', mother_organization_views.mother_organization_create.as_view(), name = 'mother_organization_create'),
    path('update/<int:pk>', mother_organization_views.mother_organization_update_view.as_view(), name = 'mother_organization_update'),
    path('delete/<int:pk>', mother_organization_views.mother_organization_delete_view, name = 'mother_organization_delete'),
    path('mother_organization_search/',mother_organization_views.search_mother_organization_view,name='search-mother_organization')
   
]
sister_organization_patterns = [
    
    path('index/', sister_organization_views.sister_organization_index, name = 'sister_organization_index'),
    path('create/', sister_organization_views.sister_organization_create_view, name = 'sister_organization_create'),
    path('ajax-district', sister_organization_views.load_districts , name = 'ajax_load_districts'),
    path('ajax-thana', sister_organization_views.load_thana , name = 'ajax_load_thanas'),
    path('update/<int:id>', sister_organization_views.sister_organization_update_view, name = 'sister_organization_update'),
    path('delete/<int:pk>', sister_organization_views.sister_organization_delete_view, name = 'sister_organization_delete'),
    path('search-sister-organization/',sister_organization_views.search_sister_organization_view,name='search-sister-organization')
   
]
branch_patterns = [
    
    path('index/', branch_views.branch_index, name = 'branch_index'),
    path('create/', branch_views.branch_create_view, name = 'branch_create'),
    # path('ajax-district', sister_organization_views.load_districts , name = 'ajax_load_districts'),
    # path('ajax-thana', sister_organization_views.load_thana , name = 'ajax_load_thanas'),
    path('update/<int:id>', branch_views.branch_update_view, name = 'branch_update'),
    path('delete/<int:pk>', branch_views.branch_delete_view, name = 'branch_delete'),
    path('search-branch/',branch_views.search_branch_view,name='branch-search')
   
]

combined_branch_patterns = [
    path('index/', combined_branch_views.combined_branch_index_view, name='combined_branch_index'),
    path('create/', combined_branch_views.combined_branch_create_view, name='combined_branch_create'),
    path('update/<int:pk>/', combined_branch_views.combined_branch_update_view, name='combined_branch_update'),
    path('delete/<int:pk>/', combined_branch_views.combined_branch_delete_view, name='combined_branch_delete'),
]

urlpatterns = [
    path('mother_organization/', include(mother_organization_patterns)),
    path('sister_organization/', include(sister_organization_patterns)),
    path('branch/', include(branch_patterns)),
    path('combined-branch/', include(combined_branch_patterns)),
]
