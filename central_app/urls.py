from django.urls import path,include
from .views import central_dashboard,employee_projection_report_views

dashboard_patterns = [
    path('dashboard/', central_dashboard.central_management_home_view, name='central_management_deshboard' )
]
employee_projection_patterns =[
    path('central-employee-projection/', employee_projection_report_views.central_employee_projections_report, name='employee_projections_report' )
]

urlpatterns = [
    path('', include(dashboard_patterns)),
    path('employee_projection/', include(employee_projection_patterns)),
]

