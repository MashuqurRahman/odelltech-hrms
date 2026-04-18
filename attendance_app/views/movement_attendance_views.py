from django.shortcuts import render,redirect, get_object_or_404
from ..models import attendance_log_models,working_shift_setup_models
from ..forms import global_forms
from ..forms import attendance_log_forms
from django.contrib.auth.decorators import login_required
from hr_app.models import employee_models,movement_models
from django.contrib import messages
from django.core.paginator import Paginator, EmptyPage, PageNotAnInteger
from django.core.serializers import serialize
from hr_app.models import employee_models
from datetime import datetime
from datetime import date
from django.urls import reverse
from django.http import HttpResponseRedirect
from attendance_app.forms import movement_attendance_forms
from ..views import global_function
from permission_app.views import permission_function
import pytz
import datetime as combine_time
utc=pytz.UTC
from mother_organization_app.models import branch_models, sister_organization_models
@login_required       
def movement_attendance_index_view(request):
    
    if request.user.is_superuser == True:
        if request.method == 'POST':
            user_form = movement_attendance_forms.SuperUserMovementAttendanceForm(request.POST)
            form=movement_attendance_forms.SuperUserMovementAttendanceMonthForm(request.POST)
            if form.is_valid() and user_form.is_valid():
                mother_organization_id = user_form.cleaned_data['mother_organization']
                sister_organization_id = user_form.cleaned_data['sister_organization']
                branch_id = user_form.cleaned_data['branch']
                year=form.cleaned_data['year']
                month=form.cleaned_data['month']
                all_movement = request.POST.getlist('movement_id')
                movement_intime = request.POST.getlist('movement')
                movement_outtime = request.POST.getlist('movement_out')
                employee_id =[{'all_movement': all_movement[i],'movement_intime': movement_intime[i],'movement_outtime': movement_outtime[i],} for i in range(len(all_movement))]
               
                movement = movement_models.Movements.objects.filter(mother_organization__id = mother_organization_id.id,sister_organization__id = sister_organization_id.id, branch__id = branch_id.id,intime__year=year,intime__month=month,status='Approved')
                for employee in employee_id:
                    employee_ids=employee['all_movement']
                    
                    move_in=employee['movement_intime']
                    
                    move_out=employee['movement_outtime']
                    
                    in_date_time_split=move_in.split(' ')
                    out_date_time_split=move_out.split(' ')
                    move_in=in_date_time_split[0]+in_date_time_split[1]+in_date_time_split[2]+in_date_time_split[3]+in_date_time_split[4].replace('.','')
                    move_out=out_date_time_split[0]+out_date_time_split[1]+out_date_time_split[2]+out_date_time_split[3]+out_date_time_split[4].replace('.','')
                    date_timeobj_in=datetime.strptime(move_in,'%B%d,%Y,%I:%M%p')
                    date_timeobj_out=datetime.strptime(move_out,'%B%d,%Y,%I:%M%p')
                    in_date=date_timeobj_in.date()
                    out_date=date_timeobj_out.date()
                    try:
                        attendance=attendance_log_models.AttendanceLogs.objects.get(employee__id=employee_ids,out_time__date=out_date)
                    except:
                        attendance=0
                    
                    if attendance:
                        movement_in=date_timeobj_in.time()
                        
                        movement_out=date_timeobj_out.time()
                        
                        log_in=attendance.in_time.time()
                        
                        log_out=attendance.out_time.time()

                        
                        if  movement_out  < log_in:
                            attendance_log_models.AttendanceLogs.objects.filter(employee=employee_ids,out_time__date=out_date).update(in_time=date_timeobj_out,biometric_id=attendance.biometric_id)
                        elif movement_in >log_out:
                            attendance_log_models.AttendanceLogs.objects.filter(employee=employee_ids,out_time__date=out_date).update(out_time=date_timeobj_in)
                    elif attendance == 0:
                        employee=employee_models.Employees.objects.get(id=employee_ids)
                        
                        attendance_log_models.AttendanceLogs.objects.create(employee=employee,in_time=date_timeobj_out,out_time=date_timeobj_in,date=in_date,input_method = 'movement_entry',shift = employee.shift_name)       
                context = {
                    'form': form,
                    'user_form':user_form,
                    'movement':movement
                }
                return render(request,'attendance_app/movement_attendance/index.html',context)
        else:
            user_form = movement_attendance_forms.SuperUserMovementAttendanceForm()
            form=movement_attendance_forms.SuperUserMovementAttendanceMonthForm()
            context={
                'form': form,
                'user_form':user_form
            }
            return render(request,'attendance_app/movement_attendance/index.html',context)
    elif request.user.user_type == 'Mother_Organization_admin':
        if request.method == 'POST':
            user_form = movement_attendance_forms.MotherUserMovementAttendanceForm(request.POST)
            form=movement_attendance_forms.SuperUserMovementAttendanceMonthForm(request.POST)
            if form.is_valid() and user_form.is_valid():
                mother_organization_id = request.user.mother_organization.id
                sister_organization_id = user_form.cleaned_data['sister_organization']
                branch_id = user_form.cleaned_data['branch']
                year=form.cleaned_data['year']
                month=form.cleaned_data['month']
                all_movement = request.POST.getlist('movement_id')
                movement_intime = request.POST.getlist('movement')
                movement_outtime = request.POST.getlist('movement_out')
                employee_id =[{'all_movement': all_movement[i],'movement_intime': movement_intime[i],'movement_outtime': movement_outtime[i],} for i in range(len(all_movement))]
               
                movement = movement_models.Movements.objects.filter(mother_organization__id = mother_organization_id,sister_organization__id = sister_organization_id.id, branch__id = branch_id.id,intime__year=year,intime__month=month,status='Approved',attendance_status=False)
                for employee in employee_id:
                    employee_ids=employee['all_movement']
                    
                    move_in=employee['movement_intime']
                    
                    move_out=employee['movement_outtime']
                    
                    in_date_time_split=move_in.split(' ')
                    out_date_time_split=move_out.split(' ')
                    move_in=in_date_time_split[0]+in_date_time_split[1]+in_date_time_split[2]+in_date_time_split[3]+in_date_time_split[4].replace('.','')
                    move_out=out_date_time_split[0]+out_date_time_split[1]+out_date_time_split[2]+out_date_time_split[3]+out_date_time_split[4].replace('.','')
                    date_timeobj_in=datetime.strptime(move_in,'%B%d,%Y,%I:%M%p')
                    date_timeobj_out=datetime.strptime(move_out,'%B%d,%Y,%I:%M%p')
                    in_date=date_timeobj_in.date()
                    out_date=date_timeobj_out.date()
                    try:
                        attendance=attendance_log_models.AttendanceLogs.objects.get(employee__id=employee_ids,out_time__date=out_date)
                    except:
                        attendance=0
                    
                    if attendance:
                        movement_in=date_timeobj_in.time()
                        
                        movement_out=date_timeobj_out.time()
                        
                        log_in=attendance.in_time.time()
                        
                        log_out=attendance.out_time.time()

                        
                        if  movement_out  < log_in:
                            attendance_log_models.AttendanceLogs.objects.filter(employee=employee_ids,out_time__date=out_date).update(in_time=date_timeobj_out,biometric_id=attendance.biometric_id)
                        elif movement_in >log_out:
                            attendance_log_models.AttendanceLogs.objects.filter(employee=employee_ids,out_time__date=out_date).update(out_time=date_timeobj_in)
                    elif attendance == 0:
                        employee=employee_models.Employees.objects.get(id=employee_ids)
                        
                        attendance_log_models.AttendanceLogs.objects.create(employee=employee,in_time=date_timeobj_out,out_time=date_timeobj_in,date=in_date,input_method = 'movement_entry',shift = employee.shift_name)       
                context = {
                    'form': form,
                    'user_form':user_form,
                    'movement':movement
                }
                return render(request,'attendance_app/movement_attendance/index.html',context)
        else:
            user_form = movement_attendance_forms.MotherUserMovementAttendanceForm()
            form=movement_attendance_forms.SuperUserMovementAttendanceMonthForm()
            context={
                'form': form,
                'user_form':user_form
            }
            return render(request,'attendance_app/movement_attendance/index.html',context)
    elif request.user.user_type == 'Sister_Organization_admin':
        if request.method == 'POST':
            user_form = movement_attendance_forms.SisterUserMovementAttendanceForm(request.POST)
            form=movement_attendance_forms.SuperUserMovementAttendanceMonthForm(request.POST)
            if form.is_valid() and user_form.is_valid():
                mother_organization_id = request.user.mother_organization.id
                sister_organization_id = request.user.sister_organization.id
                branch_id = user_form.cleaned_data['branch']
                year=form.cleaned_data['year']
                month=form.cleaned_data['month']
                movement_id_number = request.POST.getlist('movement_id')
                for id in movement_id_number:
                    print('id',id)
                    movement = movement_models.Movements.objects.get(id=id)
                    employee_ids=movement.employee.id
                    
                    move_in=movement.intime
                    
                    move_out=movement.outtime
                    date_timeobj_in = move_in
                    date_timeobj_out= move_out
                    if move_in.date() == move_out.date():
                        if move_out > move_in:
                            messages.error(request, 'Invalid Time Entry. Employee Name : {}  Movement ID : {} '.format(movement.employee, id))
                            return HttpResponseRedirect(reverse('movement-attendance-index'))

                        in_date=date_timeobj_in.date()
                        out_date=date_timeobj_out.date()
                        print("Employee IDS, ", employee_ids)
                        try:
                            attendance=attendance_log_models.AttendanceLogs.objects.get(employee__id=employee_ids,date=out_date, log_deleted = False)
                        except:
                            attendance=0
                        

                        print("Attendance  :",attendance)



                        if attendance:
                            movement_in=date_timeobj_in.time()
                            
                            movement_out=date_timeobj_out.time()
                            
                            log_in=attendance.in_time.time()
                            
                            log_out=attendance.out_time.time()
                            print("Movement Out ", move_out, "Log In", log_in, "Condition  movement_out  < log_in",movement_out  < log_in)
                            print("Movement Out ", move_out, "Log Out", log_out, "Condition movement_in >log_out",movement_in >log_out)
                            
                            if  movement_out  < log_in:
                                print("Employee IDS 2, ", employee_ids)
                                query = attendance_log_models.AttendanceLogs.objects.get(employee=employee_ids,date=out_date, log_deleted = False)
                                query.in_time = date_timeobj_out
                                # query.biometric_id = attendance.biometric_id
                                query.save()
                                # update(in_time=date_timeobj_out,biometric_id=attendance.biometric_id)
                            if movement_in >log_out:
                                print("Employee IDS, 3 ", employee_ids)
                                query = attendance_log_models.AttendanceLogs.objects.get(employee=employee_ids,date=out_date, log_deleted = False)
                                query.out_time = date_timeobj_in
                                query.save()
                                # .update(out_time=date_timeobj_in)
                        elif attendance == 0:
                            if attendance_log_models.AttendanceLogs.objects.filter(employee__id=employee_ids,date=out_date, log_deleted = True).exists():
                                query_instance = attendance_log_models.AttendanceLogs.objects.get(employee__id=employee_ids,date=out_date, log_deleted = True)
                                query_instance.delete()
                        
                            attendance_log_models.AttendanceLogs.objects.create(employee=movement.employee,in_time=date_timeobj_out,out_time=date_timeobj_in,date=out_date,input_method = "movement_entry",shift = movement.employee.shift_name) 

                        movement.attendance_status = True
                        movement.save()   
                    # else:
                    
                        
                    #     if move_out > move_in:
                    #         messages.error(request, 'Invalid Time Entry. Employee Name : {}  Movement ID : {} '.format(movement.employee, id))
                    #         return HttpResponseRedirect(reverse('movement-attendance-index'))

                    #     out_date = move_out.date()
                    #     in_date = move_in.date()
                    #     middle_date_list = []
                    #     temp_date = out_date
                    #     while temp_date < in_date-combine_time.timedelta(days=1):
                    #         temp_date = temp_date + combine_time.timedelta(days=1)
                    #         middle_date_list.append(temp_date)
                        
                    #     print("Middle Temp Date ", middle_date_list)

                    #     # 1st day (Movement) Update
                    #     first_shift_end_time = combine_time.datetime.combine(out_date,movement.employee.shift_name.end_time)
                        
                    #     try:
                    #         print("Trying")
                    #         out_date_log = attendance_log_models.AttendanceLogs.objects.get(employee=movement.employee,date = out_date,log_deleted = False)
                    #         out_date_log.in_time = min(out_date_log.in_time.replace(tzinfo=utc),move_out,out_date_log.out_time.replace(tzinfo=utc))
                            
                    #         out_date_log.out_time = max(out_date_log.out_time.replace(tzinfo=utc), first_shift_end_time.replace(tzinfo=utc))
                    #         out_date_log.save()


                    #     except:
                    #         #1st day create
                    #         attendance_log_models.AttendanceLogs.objects.create(employee=movement.employee,in_time=move_out,out_time=max(move_out.replace(tzinfo=utc),first_shift_end_time.replace(tzinfo=utc)),date = out_date) 
                            


                        
                    #     #Remaining Days
                    #     for day in middle_date_list:

                    #         print('movement',day)
                    #         middle_shift_end_time = combine_time.datetime.combine(day,movement.employee.shift_name.end_time)
                    #         middle_shift_start_time = combine_time.datetime.combine(day,movement.employee.shift_name.start_time)
                    #         employee=movement.employee

                    #         try:
                    #             #update.
                    #             out_date_log = attendance_log_models.AttendanceLogs.objects.get(employee=movement.employee,date = day,log_deleted = False)
                    #             out_date_log.in_time = min(middle_shift_start_time.replace(tzinfo=utc),out_date_log.in_time.replace(tzinfo=utc))
                                
                    #             out_date_log.out_time = max(middle_shift_end_time.replace(tzinfo=utc),out_date_log.out_time.replace(tzinfo=utc))
                    #             out_date_log.input_method = 'movement_entry'
                    #             out_date_log.save()

                    #         except:

                    #             attendance_log_models.AttendanceLogs.objects.create(employee=movement.employee,in_time=middle_shift_start_time,out_time=middle_shift_end_time,date = day,input_method = "movement_entry",shift = employee.shift_name) 

                    

                    #     #Last Day

                    #     last_shift_end_time = combine_time.datetime.combine(move_in,movement.employee.shift_name.end_time)
                    #     last_shift_start_time = combine_time.datetime.combine(move_in,movement.employee.shift_name.start_time)
                        

                    #     try:
                            
                    #         out_date_log = attendance_log_models.AttendanceLogs.objects.get(employee=movement.employee,date = in_date,log_deleted = False)
                    #         out_date_log.in_time = min(last_shift_start_time.replace(tzinfo=utc),out_date_log.in_time.replace(tzinfo=utc),move_in.replace(tzinfo=utc))
                            
                    #         out_date_log.out_time = max(out_date_log.out_time.replace(tzinfo=utc), move_in.replace(tzinfo=utc))
                    #         out_date_log.save()


                    #     except:
                    #         #last day create
                    #         attendance_log_models.AttendanceLogs.objects.create(employee=movement.employee,in_time= last_shift_start_time,out_time=move_in,date = in_date,shift = employee.shift_name) 
                        
                    #     movement.attendance_status = True
                    #     movement.save()  
                movement = movement_models.Movements.objects.filter(mother_organization__id = mother_organization_id,sister_organization__id = sister_organization_id, branch__id = branch_id.id,intime__year=year,intime__month=month,status='Approved',attendance_status=False)   
                context = {
                    'form': form,
                    'user_form':user_form,
                    'movement':movement,
                }
                return render(request,'attendance_app/movement_attendance/index.html',context)
                # movement_intime = request.POST.getlist('movement')
                # movement_outtime = request.POST.getlist('movement_out')
                # employee_id =[{'all_movement': all_movement[i],'movement_intime': movement_intime[i],'movement_outtime': movement_outtime[i],} for i in range(len(all_movement))]
               
                # movement = movement_models.Movements.objects.filter(mother_organization__id = mother_organization_id,sister_organization__id = sister_organization_id, branch__id = branch_id.id,intime__year=year,intime__month=month,status='Approved',attendance_status=False)
                # for employee in employee_id:
                #     employee_ids=employee['all_movement']
                    
                #     move_in=employee['movement_intime']
                    
                #     move_out=employee['movement_outtime']
                    
                #     in_date_time_split=move_in.split(' ')
                #     out_date_time_split=move_out.split(' ')
                #     move_in=in_date_time_split[0]+in_date_time_split[1]+in_date_time_split[2]+in_date_time_split[3]+in_date_time_split[4].replace('.','')
                #     move_out=out_date_time_split[0]+out_date_time_split[1]+out_date_time_split[2]+out_date_time_split[3]+out_date_time_split[4].replace('.','')
                #     date_timeobj_in=datetime.strptime(move_in,'%B%d,%Y,%I:%M%p')
                #     date_timeobj_out=datetime.strptime(move_out,'%B%d,%Y,%I:%M%p')
                #     in_date=date_timeobj_in.date()
                #     out_date=date_timeobj_out.date()
                #     try:
                #         attendance=attendance_log_models.AttendanceLogs.objects.get(employee__id=employee_ids,out_time__date=out_date)
                #     except:
                #         attendance=0
                    
                #     if attendance:
                #         movement_in=date_timeobj_in.time()
                        
                #         movement_out=date_timeobj_out.time()
                        
                #         log_in=attendance.in_time.time()
                        
                #         log_out=attendance.out_time.time()

                        
                #         if  movement_out  < log_in:
                #             attendance_log_models.AttendanceLogs.objects.filter(employee=employee_ids,out_time__date=out_date).update(in_time=date_timeobj_out,biometric_id=attendance.biometric_id)
                #         elif movement_in >log_out:
                #             attendance_log_models.AttendanceLogs.objects.filter(employee=employee_ids,out_time__date=out_date).update(out_time=date_timeobj_in)
                #     elif attendance == 0:
                #         employee=employee_models.Employees.objects.get(id=employee_ids)
                        
                #         attendance_log_models.AttendanceLogs.objects.create(employee=employee,in_time=date_timeobj_out,out_time=date_timeobj_in,date=in_date,input_method = 'movement_entry',shift = employee.shift_name)       
                # context = {
                #     'form': form,
                #     'user_form':user_form,
                #     'movement':movement
                # }
                # return render(request,'attendance_app/movement_attendance/index.html',context)
        else:
            user_form = movement_attendance_forms.SisterUserMovementAttendanceForm()
            user_form.fields['branch'].queryset = branch_models.Branches.objects.filter(sister_organization_id__id =request.user.sister_organization_id)
            form=movement_attendance_forms.SuperUserMovementAttendanceMonthForm()
            context={
                'form': form,
                'user_form':user_form
            }
            return render(request,'attendance_app/movement_attendance/index.html',context)
        
    elif request.user.user_type == 'Branch' or request.user.user_type == 'Regular':
        user_permission_list = permission_function.has_permissions(request)
        if 'movement_attendance_index' in user_permission_list:
            notification=global_function.notifications(request)
            if request.method == 'POST':
                form=movement_attendance_forms.SuperUserMovementAttendanceMonthForm(request.POST)
                if form.is_valid():
                    mother_organization_id = request.user.mother_organization.id
                    sister_organization_id = request.user.sister_organization.id
                    branch_id = request.user.branch.id
                    year=form.cleaned_data['year']
                    month=form.cleaned_data['month']
                    # all_movement = request.POST.getlist('movement_id')
                    movement_id_number = request.POST.getlist('movement_id')
                  
                    for id in movement_id_number:
                        movement = movement_models.Movements.objects.get(id=id)
                        employee_ids=movement.employee.id
                        
                        move_in=movement.intime
                        
                        move_out=movement.outtime
                        date_timeobj_in = move_in
                        date_timeobj_out= move_out
                        if move_in.date() == move_out.date():
                            if move_out > move_in:
                                messages.error(request, 'Invalid Time Entry. Employee Name : {}  Movement ID : {} '.format(movement.employee, id))
                                return HttpResponseRedirect(reverse('movement-attendance-index'))

                            in_date=date_timeobj_in.date()
                            out_date=date_timeobj_out.date()
                            print("Employee IDS, ", employee_ids)
                            try:
                                attendance=attendance_log_models.AttendanceLogs.objects.get(employee__id=employee_ids,date=out_date, log_deleted = False)
                            except:
                                attendance=0
                            

                            print("Attendance  :",attendance)



                            if attendance:
                                movement_in=date_timeobj_in.time()
                                
                                movement_out=date_timeobj_out.time()
                                
                                log_in=attendance.in_time.time()
                                
                                log_out=attendance.out_time.time()
                                print("Movement Out ", move_out, "Log In", log_in, "Condition  movement_out  < log_in",movement_out  < log_in)
                                print("Movement Out ", move_out, "Log Out", log_out, "Condition movement_in >log_out",movement_in >log_out)
                                
                                if  movement_out  < log_in:
                                    print("Employee IDS 2, ", employee_ids)
                                    query = attendance_log_models.AttendanceLogs.objects.get(employee=employee_ids,date=out_date, log_deleted = False)
                                    query.in_time = date_timeobj_out
                                    # query.biometric_id = attendance.biometric_id
                                    query.save()
                                    # update(in_time=date_timeobj_out,biometric_id=attendance.biometric_id)
                                if movement_in >log_out:
                                    print("Employee IDS, 3 ", employee_ids)
                                    query = attendance_log_models.AttendanceLogs.objects.get(employee=employee_ids,date=out_date, log_deleted = False)
                                    query.out_time = date_timeobj_in
                                    query.save()
                                    # .update(out_time=date_timeobj_in)
                            elif attendance == 0:
                                if attendance_log_models.AttendanceLogs.objects.filter(employee__id=employee_ids,date=out_date, log_deleted = True).exists():
                                    query_instance = attendance_log_models.AttendanceLogs.objects.get(employee__id=employee_ids,date=out_date, log_deleted = True)
                                    query_instance.delete()
                            
                                attendance_log_models.AttendanceLogs.objects.create(employee=movement.employee,in_time=date_timeobj_out,out_time=date_timeobj_in,date=out_date,input_method = "movement_entry",shift = movement.employee.shift_name) 
                                
                                print("Test movement employee id", movement.employee.id)
                            movement.attendance_status = True
                            movement.save()   
                        # else:
                        
                           
                        #     if move_out > move_in:
                        #         messages.error(request, 'Invalid Time Entry. Employee Name : {}  Movement ID : {} '.format(movement.employee, id))
                        #         return HttpResponseRedirect(reverse('movement-attendance-index'))

                        #     out_date = move_out.date()
                        #     in_date = move_in.date()
                        #     middle_date_list = []
                        #     temp_date = out_date
                        #     while temp_date < in_date-combine_time.timedelta(days=1):
                        #         temp_date = temp_date + combine_time.timedelta(days=1)
                        #         middle_date_list.append(temp_date)
                            
                        #     print("Middle Temp Date ", middle_date_list)

                        #     # 1st day (Movement) Update
                        #     first_shift_end_time = combine_time.datetime.combine(out_date,movement.employee.shift_name.end_time)
                            
                        #     try:
                        #         print("Trying")
                        #         out_date_log = attendance_log_models.AttendanceLogs.objects.get(employee=movement.employee,date = out_date,log_deleted = False)
                        #         out_date_log.in_time = min(out_date_log.in_time.replace(tzinfo=utc),move_out,out_date_log.out_time.replace(tzinfo=utc))
                                
                        #         out_date_log.out_time = max(out_date_log.out_time.replace(tzinfo=utc), first_shift_end_time.replace(tzinfo=utc))
                        #         out_date_log.save()


                        #     except:
                        #         #1st day create
                        #         attendance_log_models.AttendanceLogs.objects.create(employee=movement.employee,in_time=move_out,out_time=max(move_out.replace(tzinfo=utc),first_shift_end_time.replace(tzinfo=utc)),date = out_date) 
                                


                            
                        #     #Remaining Days
                        #     for day in middle_date_list:
                        #         middle_shift_end_time = combine_time.datetime.combine(day,movement.employee.shift_name.end_time)
                        #         middle_shift_start_time = combine_time.datetime.combine(day,movement.employee.shift_name.start_time)

                        #         try:
                        #             #update.
                        #             out_date_log = attendance_log_models.AttendanceLogs.objects.get(employee=movement.employee,date = day,log_deleted = False)
                        #             out_date_log.in_time = min(middle_shift_start_time.replace(tzinfo=utc),out_date_log.in_time.replace(tzinfo=utc))
                                    
                        #             out_date_log.out_time = max(middle_shift_end_time.replace(tzinfo=utc),out_date_log.out_time.replace(tzinfo=utc))
                        #             out_date_log.input_method = 'movement_entry'
                        #             out_date_log.save()

                        #         except:
                        #             attendance_log_models.AttendanceLogs.objects.create(employee=movement.employee,in_time=middle_shift_start_time,out_time=middle_shift_end_time,date = day,input_method = "movement_entry",shift = employee.shift_name) 


                        #     #Last Day

                        #     last_shift_end_time = combine_time.datetime.combine(move_in,movement.employee.shift_name.end_time)
                        #     last_shift_start_time = combine_time.datetime.combine(move_in,movement.employee.shift_name.start_time)
                           

                        #     try:
                               
                        #         out_date_log = attendance_log_models.AttendanceLogs.objects.get(employee=movement.employee,date = in_date,log_deleted = False)
                        #         out_date_log.in_time = min(last_shift_start_time.replace(tzinfo=utc),out_date_log.in_time.replace(tzinfo=utc),move_in.replace(tzinfo=utc))
                                
                        #         out_date_log.out_time = max(out_date_log.out_time.replace(tzinfo=utc), move_in.replace(tzinfo=utc))
                        #         out_date_log.save()


                        #     except:
                        #         #last day create
                        #         attendance_log_models.AttendanceLogs.objects.create(employee=movement.employee,in_time= last_shift_start_time,out_time=move_in,date = in_date,shift = employee.shift_name) 
                          
                        #     movement.attendance_status = True
                        #     movement.save()  


                            



                            

                    movement = movement_models.Movements.objects.filter(mother_organization__id = mother_organization_id,sister_organization__id = sister_organization_id, branch__id = branch_id,intime__year=year,intime__month=month,status='Approved',attendance_status=False)   
                    context = {
                        'form': form,
                        'movement':movement,
                        'notification':notification,
                        'user_permission_list':user_permission_list,
                    }
                    return render(request,'attendance_app/movement_attendance/index.html',context)
            else:
                form=movement_attendance_forms.SuperUserMovementAttendanceMonthForm()
                context={
                    'form': form,
                    'notification':notification,
                    'user_permission_list':user_permission_list,
                }
                return render(request,'attendance_app/movement_attendance/index.html',context)
        return render(request, 'permission_app/permission_denied/index.html', {'user_permission_list': user_permission_list})