


from django.urls import path,include
from permission_app.views import user_permissions_views, designation_permission_views



user_wise_permission_patterns = [
    
    path('create/', user_permissions_views.user_permissions_create_view, name = 'user-wise-create'),
    path('index/', user_permissions_views.user_permission_index_view, name = 'user-wise-index'),
    path('delete/<int:pk>', user_permissions_views.user_wise_permission_delete_view, name = 'user-wise-delete'),
]

designation_wise_permission_patterns = [
    
    path('create/', designation_permission_views.designation_permissions_create_view, name = 'designation-wise-create'),
    path('index/', designation_permission_views.designation_permission_index_view, name = 'designation-wise-index'),
    path('index/<int:pk>', designation_permission_views.designation_wise_permission_delete_view, name = 'designation-wise-delete'),

]


load_user_patterns = [
    path('index/', user_permissions_views.load_user, name = 'permission-user-load'),
    path('permission/', user_permissions_views.load_permission, name = 'permission-user-wise-ajax-load'),
    path('permission/', designation_permission_views.load_designation_wise_permission, name = 'designation-wise-permission-ajax-load'),
    
]

load_designation_patterns = [

    path('permission/', designation_permission_views.load_designation_wise_permission, name = 'designation-wise-permission-ajax-load'),
    
]

urlpatterns = [
    path('user-wise/', include(user_wise_permission_patterns)),
    path('designation-wise/', include(designation_wise_permission_patterns)),
    path('load-user/', include(load_user_patterns)),
    path('load-designation/', include(load_designation_patterns)),
]