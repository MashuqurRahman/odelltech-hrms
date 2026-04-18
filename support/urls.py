
from django.urls import path,include
from support.views import support_views



support_patterns=[
    path('create/', support_views.support_create_view, name = 'support-create'),
    path('index/', support_views.support_index_view, name = 'support-index'),
    path('delete/<int:pk>', support_views.support_delete_view, name = 'support-delete'), 
    path('details/<int:pk>', support_views.support_details_view, name = 'support-details'),
    path('update/<int:pk>', support_views.support_status_update_view, name = 'support-update'),
    path('support-document/delete/<int:doc_id>', support_views.support_document_delete, name = 'support_document_delete'),
    path('search/', support_views.search_support_view, name = 'support-search'),
    
    
    
]



urlpatterns = [
    path('support/',include(support_patterns)),
]
