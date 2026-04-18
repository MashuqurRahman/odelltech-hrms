from django.contrib.auth.decorators import login_required
from django.shortcuts import redirect, render, get_object_or_404


@login_required
def central_management_home_view(request):
    return render(request,'deshboard/central_management_deshboard.html')