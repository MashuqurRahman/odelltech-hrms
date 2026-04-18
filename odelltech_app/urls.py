from django.urls import path, include

from odelltech_app.views import development_planning_views, initial_requirements_views,global_ajax,setting_views,ally_brs_views,sprint_views, support_views,accounts_views, employee_views



development_planning_patterns = [
    path('index/', development_planning_views.development_planning_index_view, name='development_planning_index'),
    path('create/', development_planning_views.development_planning_create_view, name='development_planning_create'),
    path('update/<int:pk>/', development_planning_views.development_planning_update_view, name='development_planning_update'),
    path('details/<int:pk>/', development_planning_views.development_plannig_details_view, name='development_planning_details'),
    path('delete/<int:pk>/', development_planning_views.development_planning_delete_view, name='development_planning_delete'),
    
    path('reshedule/index/', development_planning_views.reshedule_planning_index_view, name='reshedule_index'),
    path('reshedule/update/<int:pk>/', development_planning_views.reshedule_planning_update_view, name='reshedule_update'),
]

initial_requirements_patterns = [
    path('index/', initial_requirements_views.initial_requirements_index_view, name='initial_requirements_index'),
    path('create/', initial_requirements_views.initial_requirements_create_view, name='initial_requirements_create'),
    path('details/<int:id>/', initial_requirements_views.initial_requirements_details, name='initial_requirements_details'),
    path('update/<int:pk>/', initial_requirements_views.initial_requirements_update_view, name='initial_requirements_update'),
    path('delete/<int:pk>/', initial_requirements_views.initial_requirements_delete_view, name='initial_requirements_delete'),
    
]

global_ajax_patterns = [
    path('load-sub-modules-from-modules', global_ajax.load_submodules_from__modules, name='load_sub_modules_from_modules'),
    path('load-sub-modules-from-modules-except-brs-is-done', global_ajax.load_submodules_from__modules_except_brs_is_done, name='load_sub_modules_from_modules_except_brs_is_done'),


]
setting_patterns = [
    path("submodules/", setting_views.submodule_list, name="submodule_list"),
    path("submodules/create/", setting_views.submodule_create, name="submodule_create"),
    path("submodules/<int:pk>/", setting_views.submodule_detail, name="submodule_detail"),
    path("submodules/<int:pk>/edit/", setting_views.submodule_update, name="submodule_update"),
    path("submodules/<int:pk>/delete/", setting_views.submodule_delete, name="submodule_delete"),
]

brs_patterns = [
    path("brs/", ally_brs_views.brs_list, name="brs_list"),
    path("brs/create/", ally_brs_views.brs_create, name="brs_create"),
    path("brs/<int:pk>/", ally_brs_views.brs_detail, name="brs_detail"),
    path("brs/<int:pk>/edit/", ally_brs_views.brs_update, name="brs_update"),
    path("brs/<int:pk>/delete/", ally_brs_views.brs_delete, name="brs_delete"),
]
userwise_requirements_patterns = [
    path("userwise-requirement-update/", initial_requirements_views.userwise_initial_requirements_index_view, name="userwise_initial_requirements_index"),


]
sprint_patterns = [
    path("sprint-index/", sprint_views.sprint_index_views, name="sprint_index"),
    path("sprint-details/<int:pk>", sprint_views.sprint_details_views, name="sprint_details"),
    path("sprint-delete/<int:pk>", sprint_views.sprint_delete_views, name="sprint_delete"),
    path("sprint-req-delete/<int:pk>/<int:id>", sprint_views.sprint_req_delete_views, name="sprint_req_delete"),

]

support_patterns = [
    path('support-view/', support_views.support_views, name='support_views'),
    path('support-index/', support_views.support_index_view, name='support_index'),
    path('support-details/<int:pk>/', support_views.support_details_view, name='support_details'),
    path('support-update/<int:pk>/', support_views.support_update_view, name='support_update'),
    path('support-delete/<int:pk>/', support_views.support_delete_view, name='support_delete'),

]

budgets_patterns = [
    path('budgets-index/', accounts_views.budgets_index_view, name='budget_index'),
    path('budgets-create/', accounts_views.budgets_create_view, name='budget_create'),
    path('budgets-update/<int:pk>/', accounts_views.budgets_update_view, name='budget_update'),
    path('budgets-delete/<int:pk>/', accounts_views.budgets_delete_view, name='budget_delete'),
    path('budgets-search/', accounts_views.budgets_search_view, name='budget_search'),

    path('earnings-index/', accounts_views.earnings_index_view, name='earning_index'),
    path('earnings-create/', accounts_views.earnings_create_view, name='earning_create'),
    path('earnings-update/<int:pk>/', accounts_views.earnings_update_view, name='earning_update'),
    path('earnings-delete/<int:pk>/', accounts_views.earning_delete_view, name='earning_delete'),
    path('earnings-search/', accounts_views.earnings_search_view, name='earning_search'),

    path('expense-budget/index/', accounts_views.expense_budget_index, name='expense_budget_index'), 
    path('expense-budget/create/', accounts_views.expense_budget_create, name='expense_budget_create'), 
    path('expense-budget/update/<int:pk>/', accounts_views.expense_budget_update, name='expense_budget_update'), 
    path('expense-budget/delete/<int:pk>/', accounts_views.expense_budget_delete, name='expense_budget_delete'), 
    path('expense-budget/search/', accounts_views.expense_budget_search, name='expense_budget_search'),

    path('expense-index/', accounts_views.expense_index_view, name='expense_index'), 
    path('expense-create/', accounts_views.expense_create_view, name='expense_create'),
    path('expense-update/<int:pk>/', accounts_views.expense_update_view, name='expense_update'),
    path('expense-delete/<int:pk>/', accounts_views.expense_delete_view, name='expense_delete'),

    path('ajax/load-expense-budgets/', global_ajax.load_budget_date_and_month_wise, name='load_budget_date_and_month_wise'), 
]
employee_patterns = [
    path('employee-list/', employee_views.employee_list_view, name='employee_list'),
    path('employee/id-card/<int:pk>/', employee_views.employee_id_card_view, name='employee_id_card'),
]

urlpatterns = [
    path('development-planning/', include(development_planning_patterns)),
    path('initial-requirements/', include(initial_requirements_patterns)),
    path('global-ajax/', include(global_ajax_patterns)),
    path('settings/', include(setting_patterns)),
    path('ally-brs/', include(brs_patterns)),
    path('requirements/', include(userwise_requirements_patterns)),
    path('sprints/', include(sprint_patterns)),
    path('support/', include(support_patterns)),
    path('budgets/', include(budgets_patterns)),
    path('employee/', include(employee_patterns)),

]

