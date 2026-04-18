from django.shortcuts import render, redirect
# from . import attendance_device_models
from ..forms import attendance_device_forms
from ..forms import global_forms
from ..models import attendance_device_models
from django.urls import reverse
from django.contrib import messages
from django.http import HttpResponseRedirect
from ..views import global_function
# from ...mother_organization_app.models import sister_organization_models
from mother_organization_app.models import sister_organization_models, mother_organization_models,branch_models
from permission_app.views import permission_function


def attendance_device_create_view(request):
    user_permission_list = permission_function.has_permissions(request)
    if 'attendance_device_add' in user_permission_list or request.user.user_type == 'Sister_Organization_admin' or request.user.user_type == 'Mother_Organization_admin' or request.user.is_superuser == True:
        
        if request.user.user_type == 'Mother_Organization_admin':
            notification=global_function.notifications(request)
            form = attendance_device_forms.MotherAdminCreateAttendanceDeviceForm()
            form.fields['sister_organization'].queryset = sister_organization_models.SisterOrganizations.objects.filter(mother_organization_id__id =request.user.mother_organization_id)
            if request.method == 'POST':
                form = attendance_device_forms.MotherAdminCreateAttendanceDeviceForm(request.POST)
                if form.is_valid():
                    form = form.save(commit=False)
                    form.mother_organization = mother_organization_models.MotherOrganizations.objects.get(id = request.user.mother_organization_id)
                    form.save()
                    form = attendance_device_forms.MotherAdminCreateAttendanceDeviceForm()
                    return HttpResponseRedirect(reverse('attendance-device-index'))  
            context = {
                'form': form,
                'notification':notification,
                'user_permission_list': user_permission_list,
            }
            return render(request, 'hr_app/attendance_device/create_attendance_device.html', context)
        
        elif request.user.user_type == 'Sister_Organization_admin':
            notification=global_function.notifications(request)
            form = attendance_device_forms.SisterAdminCreateAttendanceDeviceForm()
            form.fields['branch'].queryset = branch_models.Branches.objects.filter(sister_organization__id = request.user.sister_organization_id).order_by('name_en')
            if request.method == 'POST':
                form = attendance_device_forms.SisterAdminCreateAttendanceDeviceForm(request.POST)
                if form.is_valid():
                    form = form.save(commit=False)
                    form.mother_organization = mother_organization_models.MotherOrganizations.objects.get(id = request.user.mother_organization_id)
                    form.sister_organization_id=request.user.sister_organization_id
                    form.save()
                    return HttpResponseRedirect(reverse('attendance-device-index'))  
            context = {
                'form': form,
                'notification':notification,
                'user_permission_list': user_permission_list,
            }
            return render(request, 'hr_app/attendance_device/create_attendance_device.html', context)

        elif request.user.user_type == 'Branch' or request.user.user_type == 'Regular':
            notification=global_function.notifications(request)
            form = attendance_device_forms.UserCreateAttendanceDeviceForm()
            if request.method == 'POST':
                form = attendance_device_forms.UserCreateAttendanceDeviceForm(request.POST)
                if form.is_valid():
                    form = form.save(commit=False)
                    form.mother_organization = mother_organization_models.MotherOrganizations.objects.get(id = request.user.mother_organization_id)
                    form.sister_organization_id=request.user.sister_organization_id
                    form.branch_id=request.user.branch_id
                    form.save()
                    return HttpResponseRedirect(reverse('attendance-device-index'))  
            context = {
                'form': form,
                'notification':notification,
                'user_permission_list': user_permission_list,
            }
            return render(request, 'hr_app/attendance_device/create_attendance_device.html', context)

        elif request.user.is_superuser == True:
            form = attendance_device_forms.SuperUserCreateAttendanceDeviceForm()
            if request.method == 'POST':
                form = attendance_device_forms.SuperUserCreateAttendanceDeviceForm(request.POST)
                if form.is_valid():
                    form.save()
                    form = attendance_device_forms.SuperUserCreateAttendanceDeviceForm()
                    return HttpResponseRedirect(reverse('attendance-device-index')) 
            context = {
                'form': form,
                'user_permission_list': user_permission_list,
            }
            return render(request, 'hr_app/attendance_device/create_attendance_device.html', context)

    else:
        return render(request, 'permission_app/permission_denied/index.html', {'user_permission_list': user_permission_list})


def attendance_device_index_view(request):
    
    user_permission_list = permission_function.has_permissions(request)
    if 'attendance_device_index' in user_permission_list or request.user.user_type == 'Sister_Organization_admin' or request.user.user_type == 'Mother_Organization_admin' or request.user.is_superuser == True:
    
        if request.user.is_superuser == True:
            if request.method == 'POST':
                form = global_forms.SuperUserSearchForms(request.POST)
                if form.is_valid():
                    mother_organization_id = form.cleaned_data['mother_organization']
                    sister_organization_id = form.cleaned_data['sister_organization']
                    branch_id = form.cleaned_data['branch']
                    attendace_device_list = attendance_device_models.AttendanceDevices.objects.filter(mother_organization__id=mother_organization_id.id, sister_organization__id = sister_organization_id.id, branch__id = branch_id.id)
                    form = global_forms.SuperUserSearchForms()
                    context = {
                        'attendance_device_list':attendace_device_list,
                        'form': form,
                        'user_permission_list': user_permission_list,
                        
                        }
                    return render(request, 'hr_app/attendance_device/index_attendance_device.html', context)
            else:
                form = global_forms.SuperUserSearchForms()
            context = {
                'form': form,
                'user_permission_list': user_permission_list,
                }
            return render(request, 'hr_app/attendance_device/index_attendance_device.html', context)
        
        elif request.user.user_type == 'Mother_Organization_admin':
            notification=global_function.notifications(request)
            if request.method == 'POST':
                form = global_forms.MotherAdminSearchForms(request.POST)
                if form.is_valid():
                    sister_organization_id = form.cleaned_data['sister_organization']
                    branch_id = form.cleaned_data['branch']
                    attendace_device_list = attendance_device_models.AttendanceDevices.objects.filter(mother_organization__id=request.user.mother_organization_id, sister_organization__id = sister_organization_id.id, branch__id = branch_id.id)
                    form = global_forms.SuperUserSearchForms()
                    context = {
                        'attendance_device_list':attendace_device_list,
                        'form': form,
                        'notification':notification,
                        'user_permission_list': user_permission_list,
                        }
                    return render(request, 'hr_app/attendance_device/index_attendance_device.html', context)
            else:
                form = global_forms.MotherAdminSearchForms()
                form.fields['sister_organization'].queryset = sister_organization_models.SisterOrganizations.objects.filter(mother_organization__id = request.user.mother_organization_id).order_by('name_en')
            context = {
                'form': form,
                'notification':notification,
                'user_permission_list': user_permission_list,
                }
            return render(request, 'hr_app/attendance_device/index_attendance_device.html', context)
        elif request.user.user_type == 'Sister_Organization_admin':
            notification=global_function.notifications(request)
            if request.method == 'POST':
                form = global_forms.SisterAdminSearchForms(request.POST)
                if form.is_valid():
                    sister_organization_id = request.user.sister_organization_id
                    branch_id = form.cleaned_data['branch']
                    attendace_device_list = attendance_device_models.AttendanceDevices.objects.filter(mother_organization__id=request.user.mother_organization_id, sister_organization__id = sister_organization_id, branch__id = branch_id.id)
                    context = {
                        'attendance_device_list':attendace_device_list,
                        'form': form,
                        'notification':notification,
                        'user_permission_list': user_permission_list,
                        }
                    return render(request, 'hr_app/attendance_device/index_attendance_device.html', context)
            else:
                form = global_forms.SisterAdminSearchForms()
                form.fields['branch'].queryset = sister_organization_models.SisterOrganizations.objects.filter(mother_organization__id = request.user.mother_organization_id).order_by('name_en')
            context = {
                'form': form,
                'notification':notification,
                'user_permission_list': user_permission_list,
                }
            return render(request, 'hr_app/attendance_device/index_attendance_device.html', context)
        elif request.user.user_type == 'Branch' or request.user.user_type == 'Regular':
            notification=global_function.notifications(request)
            attendace_device_list = attendance_device_models.AttendanceDevices.objects.filter(mother_organization__id=request.user.mother_organization_id, sister_organization__id =request.user. sister_organization_id, branch__id = request.user.branch_id)
            context = {
                'attendance_device_list':attendace_device_list,
                'notification':notification,
                'user_permission_list': user_permission_list,
            }
            return render(request, 'hr_app/attendance_device/index_attendance_device.html', context)
    else:
        return render(request, 'permission_app/permission_denied/index.html', {'user_permission_list': user_permission_list})
    

def attendance_device_update(request, pk):
    user_permission_list = permission_function.has_permissions(request)
    if 'attendance_device_update' in user_permission_list or request.user.user_type == 'Sister_Organization_admin' or request.user.user_type == 'Mother_Organization_admin' or request.user.is_superuser == True:
        if request.user.is_superuser == True:
            get_device = attendance_device_models.AttendanceDevices.objects.get(id=pk)
            form = attendance_device_forms.SuperUserUpdateeAttendanceDeviceForm(instance=get_device)
            form.fields['sister_organization'].queryset = sister_organization_models.SisterOrganizations.objects.filter(mother_organization__id=get_device.mother_organization.id)
            form.fields['branch'].queryset = branch_models.Branches.objects.filter(sister_organization__id=get_device.sister_organization.id)
            if request.method == 'POST':
                form = attendance_device_forms.SuperUserUpdateeAttendanceDeviceForm(request.POST, instance=get_device)
                if form.is_valid():
                    form.save()
                    messages.success(request, 'Success: Attendance Device Update!!')
                    return redirect('attendance-device-index')
            context = {
                'form': form,
                'user_permission_list': user_permission_list,
            }
            return render(request, 'hr_app/attendance_device/update_attendance_device.html', context)
        
        elif request.user.user_type == 'Mother_Organization_admin':
            get_device = attendance_device_models.AttendanceDevices.objects.get(id=pk)
            form = attendance_device_forms.MotherAdminUpdateAttendanceDeviceForm(instance=get_device)
            form.fields['branch'].queryset = branch_models.Branches.objects.filter(sister_organization__id=get_device.sister_organization.id)
            if request.method == 'POST':
                form = attendance_device_forms.MotherAdminUpdateAttendanceDeviceForm(request.POST, instance=get_device)
                if form.is_valid():
                    form.save()
                    messages.success(request, 'Success: Attendance Device Update!!')
                    return redirect('attendance-device-index')
            context = {
                'form': form,
                'user_permission_list': user_permission_list,
            }
            return render(request, 'hr_app/attendance_device/update_attendance_device.html', context)
        
        elif request.user.user_type == 'Sister_Organization_admin':
            get_device = attendance_device_models.AttendanceDevices.objects.get(id=pk)
            form = attendance_device_forms.SisterAdminCreateAttendanceDeviceForm(instance=get_device)
            form.fields['branch'].queryset = branch_models.Branches.objects.filter(sister_organization__id=get_device.sister_organization.id)
            if request.method == 'POST':
                form = attendance_device_forms.SisterAdminCreateAttendanceDeviceForm(request.POST, instance=get_device)
                if form.is_valid():
                    form.save()
                    messages.success(request, 'Success: Attendance Device Update!!')
                    return redirect('attendance-device-index')
            context = {
                'form': form,
                'user_permission_list': user_permission_list,
            }
            return render(request, 'hr_app/attendance_device/update_attendance_device.html', context)
        elif request.user.user_type == 'Branch' or request.user.user_type == 'Regular':
            get_device = attendance_device_models.AttendanceDevices.objects.get(id=pk)
            form = attendance_device_forms.UserCreateAttendanceDeviceForm(instance=get_device)
            if request.method == 'POST':
                form = attendance_device_forms.UserCreateAttendanceDeviceForm(request.POST, instance=get_device)
                if form.is_valid():
                    form.save()
                    messages.success(request, 'Success: Attendance Device Update!!')
                    return redirect('attendance-device-index')
            context = {
                'form': form,
                'user_permission_list': user_permission_list,
            }
            return render(request, 'hr_app/attendance_device/update_attendance_device.html', context)
    

    else:
        return render(request, 'permission_app/permission_denied/index.html', {'user_permission_list': user_permission_list})


def search_attendance_device_view(request):
    if request.user.is_superuser == True:
        attendance_device= request.GET.get('attendance_device')
        attendance_device_list=attendance_device_models.AttendanceDevices.objects.filter(name_en__icontains=attendance_device)|attendance_device_models.AttendanceDevices.objects.filter(mother_organization__name_en__icontains=attendance_device)|attendance_device_models.AttendanceDevices.objects.filter(sister_organization__name_en__icontains=attendance_device)|attendance_device_models.AttendanceDevices.objects.filter(branch__name_en__icontains=attendance_device)
    elif request.user.user_type == 'Mother_Organization_admin':
        attendance_device= request.GET.get('attendance_device')
        attendance_device_list=attendance_device_models.AttendanceDevices.objects.filter(name_en__icontains=attendance_device,mother_organization=request.user.mother_organization)|attendance_device_models.AttendanceDevices.objects.filter(mother_organization__name_en__icontains=attendance_device,mother_organization=request.user.mother_organization)|attendance_device_models.AttendanceDevices.objects.filter(sister_organization__name_en__icontains=attendance_device,mother_organization=request.user.mother_organization)|attendance_device_models.AttendanceDevices.objects.filter(branch__name_en__icontains=attendance_device,mother_organization=request.user.mother_organization)
    elif request.user.user_type == 'Sister_Organization_admin':
        attendance_device= request.GET.get('attendance_device')
        attendance_device_list=attendance_device_models.AttendanceDevices.objects.filter(name_en__icontains=attendance_device,mother_organization=request.user.mother_organization,sister_organization=request.user.sister_organization)|attendance_device_models.AttendanceDevices.objects.filter(mother_organization__name_en__icontains=attendance_device,mother_organization=request.user.mother_organization,sister_organization=request.user.sister_organization)|attendance_device_models.AttendanceDevices.objects.filter(sister_organization__name_en__icontains=attendance_device,mother_organization=request.user.mother_organization,sister_organization=request.user.sister_organization)|attendance_device_models.AttendanceDevices.objects.filter(branch__name_en__icontains=attendance_device,mother_organization=request.user.mother_organization,sister_organization=request.user.sister_organization)
    elif request.user.user_type == 'Branch' or request.user.user_type == 'Regular':
        attendance_device= request.GET.get('attendance_device')
        attendance_device_list=attendance_device_models.AttendanceDevices.objects.filter(name_en__icontains=attendance_device,mother_organization=request.user.mother_organization,sister_organization=request.user.sister_organization,branch=request.user.branch)|attendance_device_models.AttendanceDevices.objects.filter(mother_organization__name_en__icontains=attendance_device,mother_organization=request.user.mother_organization,sister_organization=request.user.sister_organization,branch=request.user.branch)|attendance_device_models.AttendanceDevices.objects.filter(sister_organization__name_en__icontains=attendance_device,mother_organization=request.user.mother_organization,sister_organization=request.user.sister_organization,branch=request.user.branch)|attendance_device_models.AttendanceDevices.objects.filter(branch__name_en__icontains=attendance_device,mother_organization=request.user.mother_organization,sister_organization=request.user.sister_organization,branch=request.user.branch)
        
    return render(request, 'hr_app/attendance_device/search.html', {'attendance_device_list':attendance_device_list })

