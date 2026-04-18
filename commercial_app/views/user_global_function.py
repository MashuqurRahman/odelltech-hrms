from django.shortcuts import render,redirect, get_object_or_404
from ..models import module_models,user_managaement_models
from ..forms import module_forms,user_managaement_forms
from django.contrib.auth.decorators import login_required
from django.urls import reverse_lazy
from django.db.models import Count
from django.core.paginator import Paginator, EmptyPage, PageNotAnInteger
from django.urls import reverse
from django.contrib import messages
from django.http import HttpResponseRedirect
# from ..views import global_function
from permission_app.views.permission_function import has_permissions

from registration_app.models import user_models


def com_user_permission_check(request):

    user_module_list=user_managaement_models.CommercialUsers.objects.filter(user=request.user).values_list('module__module',flat=True)
    # print('user_module_list',list(user_module_list))
    return list(user_module_list)