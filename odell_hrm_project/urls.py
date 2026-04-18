"""odell_hrm_project URL Configuration

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/3.2/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""
from django.contrib import admin
from django.urls import path,include
from django.conf.urls.static import static
from django.conf import settings

urlpatterns = [
    path('odelltechmd/', admin.site.urls),
    path('',include('home_app.urls')),
    path('registration/',include('registration_app.urls')),
    path('mother-organization/',include('mother_organization_app.urls')),
    path('hr/',include('hr_app.urls')),
    path('report/',include('report_app.urls')),
    path('benefit/',include('payroll_app.urls')),
    path('permission/',include('permission_app.urls')),
    path('support/',include('support.urls')),
    path('account/',include('accounts_app.urls')),
    path('attendance-log/',include('attendance_app.urls')),
    path('factory/',include('buyer_app.urls')),
    path('merchant/',include('merchant_app.urls')),
    path('sample/',include('sample_app.urls')),
    path('report/',include('merchant_report_app.urls')),
    path('finance_and_banking/',include('f_nd_b_app.urls')),
    path('ie/',include('ie_app.urls')),
    path('summernote/', include('django_summernote.urls')),
    path('commercial/',include('commercial_app.urls')),
    path('odelltech/', include('odelltech_app.urls')),

    # path('__debug__/', include('debug_toolbar.urls')),
    
]+ static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)\
  + static(settings.STATIC_URL, document_root=settings.STATIC_ROOT)
