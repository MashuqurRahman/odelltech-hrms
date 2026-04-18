from django import forms
from . import choices
from ..models import employee_models
from ..models import designation_models, department_models, attendance_device_models,working_place_models,skills_models
from django.utils.translation import gettext_lazy as _
from django.forms import modelformset_factory,formset_factory
from registration_app.models import user_models
from mother_organization_app.models import branch_models, sister_organization_models, mother_organization_models
from attendance_app.models import working_shift_setup_models
from django.forms import ModelForm, Textarea

class DateInput(forms.DateInput):
    input_type = 'date'

class SuperUserEmployeeInformationForm(forms.ModelForm):
    
    class Meta:
        model = employee_models.Employees
        fields = '__all__'
        exclude = ('age','auto_increment_code','basic')
        labels = {
            'name_en' : "Name(English)",
            'name_bn' : "Name(Bengali)",
            'father_name_en':"Father Name(English)",
            'father_name_bn':"Father Name(Bengali)",
            'mother_name_en':"Mother Name(English)",
            'mother_name_bn':"Mother Name(Bengali)",
            'working_place':"Work Place/Salary Unit", 
            'Permanent_area_name':"Permanent Village name",
            'Present_area_name':"Present Village name",
            'duty_mode':"Duty Mode",
            'ot_mode':"OT Mode",
            'fixed_ot_rate':"Fixed OT Rate",
        }
        widgets = {
                'remarks': Textarea(attrs={'cols': 1, 'rows': 1}),
            }
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        self.fields['present_division'].empty_label = "--SELECT--"
        self.fields['present_district'].empty_label = "--SELECT--"
        self.fields['permanent_division'].empty_label = "--SELECT--"
        self.fields['permanent_district'].empty_label = "--SELECT--"
        self.fields['present_thana'].empty_label = "--SELECT--"
        self.fields['permanent_thana'].empty_label = "--SELECT--"
        self.fields['leave_approver'].empty_label = "--SELECT--"
        self.fields['user'].empty_label = "--SELECT--"

        self.fields['mother_organization'].empty_label = "--SELECT--"
        self.fields['sister_organization'].empty_label = "--SELECT--"
        self.fields['branch'].empty_label = "--SELECT--"        
        self.fields['department'].empty_label = "--SELECT--"
        self.fields['designation'].empty_label = "--SELECT--"
        self.fields['shift_name'].empty_label = "--SELECT--"
        
       
        self.fields['sister_organization'].queryset = sister_organization_models.SisterOrganizations.objects.none()
        self.fields['branch'].queryset = branch_models.Branches.objects.none()
        self.fields['shift_name'].queryset = working_shift_setup_models.WorkingShiftSetup.objects.none()
        self.fields['department'].queryset = department_models.Departments.objects.none()
        self.fields['leave_approver'].queryset = employee_models.Employees.objects.none()
        if 'mother_organization' in self.data and 'sister_organization' in self.data and 'branch' in self.data:
            try:
                mother_organization_id = int(self.data.get('mother_organization'))
                sister_organization_id = int(self.data.get('sister_organization'))
                branch_id = int(self.data.get('branch'))

                self.fields['sister_organization'].queryset = sister_organization_models.SisterOrganizations.objects.filter(mother_organization__id=mother_organization_id).order_by('name_en')
                self.fields['branch'].queryset = branch_models.Branches.objects.filter(sister_organization__id=sister_organization_id).order_by('name_en')
                self.fields['department'].queryset = department_models.Departments.objects.filter(branch__id=branch_id).order_by('name_en')
                self.fields['shift_name'].queryset = working_shift_setup_models.WorkingShiftSetup.objects.filter(branch__id=branch_id).order_by('shift_name')
                self.fields['leave_approver'].queryset =employee_models.Employees.objects.filter(branch__id=branch_id).order_by('name_en')
            except (ValueError, TypeError):
                pass  # invalid input from the client; ignore and fallback to empty City queryset
        
        elif self.instance.pk:
                self.fields['branch'].queryset = branch_models.Branches.objects.all()



        self.fields['present_district'].queryset = sister_organization_models.Districts.objects.none()
        self.fields['present_thana'].queryset = sister_organization_models.Thanas.objects.none()
        self.fields['permanent_district'].queryset = sister_organization_models.Districts.objects.none()
        self.fields['permanent_thana'].queryset = sister_organization_models.Thanas.objects.none()
        self.fields['designation'].queryset = designation_models.Designations.objects.none()
        
        


        if  'department' in self.data:
            
            
            try:
                department_id=int(self.data.get('department'))
                self.fields['designation'].queryset = designation_models.Designations.objects.filter(department__id=department_id).order_by('name_en')
                
                if 'present_division' in self.data  and 'present_district' in self.data:
                
                    division_id = int(self.data.get('present_division'))
                    district_id = int(self.data.get('present_district'))
                    permanent_division_id = int(self.data.get('permanent_division'))
                    permanent_district_id = int(self.data.get('permanent_district'))
                    
                    
                    self.fields['present_district'].queryset = sister_organization_models.Districts.objects.filter(division__id=division_id).order_by('name')
                    self.fields['present_thana'].queryset = sister_organization_models.Thanas.objects.filter(district__id=district_id).order_by('name')
                    self.fields['permanent_district'].queryset = sister_organization_models.Districts.objects.filter(division__id=permanent_division_id).order_by('name')
                    self.fields['permanent_thana'].queryset = sister_organization_models.Thanas.objects.filter(district__id=permanent_district_id).order_by('name')
                
              
                
            except (ValueError, TypeError):
                pass  # invalid input from the client; ignore and fallback to empty City queryset
        elif self.instance.pk:
             
                self.fields['present_district'].queryset = sister_organization_models.Districts.objects.all()
                self.fields['present_thana'].queryset = sister_organization_models.Thanas.objects.all()
                self.fields['permanent_district'].queryset = sister_organization_models.Districts.objects.all()
                self.fields['permanent_thana'].queryset = sister_organization_models.Thanas.objects.all()
                self.fields['designation'].queryset = designation_models.Designations.objects.all()
                
class SuperUserEmployeeInformationUpdateForm(forms.ModelForm):
    
    class Meta:
        model = employee_models.Employees
        fields = '__all__'
        exclude = ('age','auto_increment_code','basic','emplyment_status')
        labels = {
            'name_en' : "Name(English)",
            'name_bn' : "Name(Bengali)",
            'father_name_en':"Father Name(English)",
            'father_name_bn':"Father Name(Bengali)",
            'mother_name_en':"Mother Name(English)",
            'mother_name_bn':"Mother Name(Bengali)",
            'working_place':"Work Place/Salary Unit", 
            'Permanent_area_name':"Permanent Village name",
            'Present_area_name':"Present Village name",
            'duty_mode':"Duty Mode",
            'ot_mode':"OT Mode",
            'fixed_ot_rate':"Fixed OT Rate",
        }
        widgets = {
            'remarks': Textarea(attrs={'cols': 1, 'rows': 1}),
            }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        self.fields['present_division'].empty_label = "--SELECT--"
        self.fields['present_district'].empty_label = "--SELECT--"
        self.fields['permanent_division'].empty_label = "--SELECT--"
        self.fields['permanent_district'].empty_label = "--SELECT--"
        self.fields['present_thana'].empty_label = "--SELECT--"
        self.fields['permanent_thana'].empty_label = "--SELECT--"
        self.fields['leave_approver'].empty_label = "--SELECT--"
        self.fields['user'].empty_label = "--SELECT--"

        self.fields['mother_organization'].empty_label = "--SELECT--"
        self.fields['sister_organization'].empty_label = "--SELECT--"
        self.fields['branch'].empty_label = "--SELECT--"        
        self.fields['department'].empty_label = "--SELECT--"
        self.fields['designation'].empty_label = "--SELECT--"
        self.fields['shift_name'].empty_label = "--SELECT--"
        
       
        self.fields['sister_organization'].queryset = sister_organization_models.SisterOrganizations.objects.none()
        self.fields['branch'].queryset = branch_models.Branches.objects.none()
        self.fields['shift_name'].queryset = working_shift_setup_models.WorkingShiftSetup.objects.none()
        self.fields['department'].queryset = department_models.Departments.objects.none()
        if 'mother_organization' in self.data and 'sister_organization' in self.data and 'branch' in self.data:
            try:
                mother_organization_id = int(self.data.get('mother_organization'))
                sister_organization_id = int(self.data.get('sister_organization'))
                branch_id = int(self.data.get('branch'))

                self.fields['sister_organization'].queryset = sister_organization_models.SisterOrganizations.objects.filter(mother_organization__id=mother_organization_id).order_by('name_en')
                self.fields['branch'].queryset = branch_models.Branches.objects.filter(sister_organization__id=sister_organization_id).order_by('name_en')
                self.fields['department'].queryset = department_models.Departments.objects.filter(branch__id=branch_id).order_by('name_en')
                self.fields['shift_name'].queryset = working_shift_setup_models.WorkingShiftSetup.objects.filter(branch__id=branch_id).order_by('shift_name')

            except (ValueError, TypeError):
                pass  # invalid input from the client; ignore and fallback to empty City queryset
        
        elif self.instance.pk:
                self.fields['branch'].queryset = branch_models.Branches.objects.all()



        self.fields['present_district'].queryset = sister_organization_models.Districts.objects.none()
        self.fields['present_thana'].queryset = sister_organization_models.Thanas.objects.none()
        self.fields['permanent_district'].queryset = sister_organization_models.Districts.objects.none()
        self.fields['permanent_thana'].queryset = sister_organization_models.Thanas.objects.none()
        self.fields['designation'].queryset = designation_models.Designations.objects.none()

        
        


        if  'department' in self.data:
            
            
            try:
                department_id=int(self.data.get('department'))
                self.fields['designation'].queryset = designation_models.Designations.objects.filter(department__id=department_id).order_by('name_en')
                
                if 'present_division' in self.data  and 'present_district' in self.data:
                
                    division_id = int(self.data.get('present_division'))
                    district_id = int(self.data.get('present_district'))
                    permanent_division_id = int(self.data.get('permanent_division'))
                    permanent_district_id = int(self.data.get('permanent_district'))
                    
                    
                    self.fields['present_district'].queryset = sister_organization_models.Districts.objects.filter(division__id=division_id).order_by('name')
                    self.fields['present_thana'].queryset = sister_organization_models.Thanas.objects.filter(district__id=district_id).order_by('name')
                    self.fields['permanent_district'].queryset = sister_organization_models.Districts.objects.filter(division__id=permanent_division_id).order_by('name')
                    self.fields['permanent_thana'].queryset = sister_organization_models.Thanas.objects.filter(district__id=permanent_district_id).order_by('name')
                
              
                
            except (ValueError, TypeError):
                pass  # invalid input from the client; ignore and fallback to empty City queryset
        elif self.instance.pk:
             
                self.fields['present_district'].queryset = sister_organization_models.Districts.objects.all()
                self.fields['present_thana'].queryset = sister_organization_models.Thanas.objects.all()
                self.fields['permanent_district'].queryset = sister_organization_models.Districts.objects.all()
                self.fields['permanent_thana'].queryset = sister_organization_models.Thanas.objects.all()
                self.fields['designation'].queryset = designation_models.Designations.objects.all()



class BiometricIdCreateForm(forms.ModelForm):
    
    class Meta:
        model = employee_models.BiometricIDs
        fields = '__all__'
        exclude = ('mother_organization','sister_organization','branch',)
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # self.request=kwargs.pop('request')
        # print(self.request)
        self.fields['device'].empty_label = "--SELECT--"
        self.fields['device'].queryset = attendance_device_models.AttendanceDevices.objects.none()
            

        # self.fields['branch'].queryset = branch_models.Branches.objects.none()
        # print(self.data)

        if 'branch' in self.data:
            branch_id = int(self.data.get('branch'))
            self.fields['device'].queryset = attendance_device_models.AttendanceDevices.objects.filter(branch__id=branch_id).order_by('name_en')
        elif 'department' in self.data:
            
            dept_id = int(self.data.get('department'))
            dept_object = department_models.Departments.objects.get(id=dept_id)
            branch = dept_object.branch
            self.fields['device'].queryset = attendance_device_models.AttendanceDevices.objects.filter(branch = branch).order_by('name_en')

        

BiometricIdCreateFormset = formset_factory(BiometricIdCreateForm)
BiometricIdCreateupdateFormset = modelformset_factory(employee_models.BiometricIDs, fields ='__all__',exclude=('mother_organization','sister_organization','branch',),extra=1)




class MotherUserEmployeeInformationForm(forms.ModelForm):
    
    class Meta:
        model = employee_models.Employees
        fields = ('name_en','name_bn','father_name_en','father_name_bn','mother_name_en','mother_name_bn','spouse_name','gender','marital_status','blood_group','over_time','birth_date','nid','nationality','mobile','email','present_area_name','present_house_no','present_road_no','present_sector_no','present_section_no','present_division','present_district','present_thana','present_PostOffice','permanent_area_name','permanent_house_no','permanent_road_no','permanent_sector_no','permanent_section_no','permanent_division','permanent_district','permanent_thana','permanent_PostOffice','department','designation','user','employee_code','leave_approver','emplyment_status','joining_date','grade','gross_salary','emergency_contact_no','emergency_contact_address','bank_ac','bank_name','rocket_number','committed_operation','comitted_production_per_hour','image','sister_organization','branch','shift_name','work_place','birth_certificate','tax','lunch_bill','remarks','Religion','salary_mode','duty_mode','ot_mode','fixed_ot_rate',)
        exclude = ('age','auto_increment_code','basic')
        labels = {
            'name_en' : "Name(English)",
            'name_bn' : "Name(Bengali)",
            'father_name_en':"Father Name(English)",
            'father_name_bn':"Father Name(Bengali)",
            'mother_name_en':"Mother Name(English)",
            'mother_name_bn':"Mother Name(Bengali)",
            'working_place':"Work Place/Salary Unit", 
            'Permanent_area_name':"Permanent Village name",
            'Present_area_name':"Present Village name",
            'duty_mode':"Duty Mode",
            'ot_mode':"OT Mode",
            'fixed_ot_rate':"Fixed OT Rate",
                      

        }
        widgets = {
                'remarks': Textarea(attrs={'cols': 1, 'rows': 1}),
            }
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        self.fields['present_division'].empty_label = "--SELECT--"
        self.fields['present_district'].empty_label = "--SELECT--"
        self.fields['permanent_division'].empty_label = "--SELECT--"
        self.fields['permanent_district'].empty_label = "--SELECT--"
        self.fields['present_thana'].empty_label = "--SELECT--"
        self.fields['permanent_thana'].empty_label = "--SELECT--"
        self.fields['department'].empty_label = "--SELECT--"
        self.fields['designation'].empty_label = "--SELECT--"
        self.fields['leave_approver'].empty_label = "--SELECT--"
        self.fields['user'].empty_label = "--SELECT--"
        self.fields['sister_organization'].empty_label = "--SELECT--"
        self.fields['branch'].empty_label = "--SELECT--"
        self.fields['shift_name'].empty_label = "--SELECT--"


        self.fields['branch'].queryset = branch_models.Branches.objects.none()
        
        if 'sister_organization' in self.data:
            try:
                sister_organization_id = int(self.data.get('sister_organization'))
                self.fields['branch'].queryset = branch_models.Branches.objects.filter(sister_organization__id=sister_organization_id).order_by('name_en')
            
            except (ValueError, TypeError):
                pass  # invalid input from the client; ignore and fallback to empty City queryset
        
        elif self.instance.pk:
                self.fields['branch'].queryset = branch_models.Branches.objects.all()


        self.fields['present_district'].queryset = sister_organization_models.Districts.objects.none()
        self.fields['present_thana'].queryset = sister_organization_models.Thanas.objects.none()
        self.fields['permanent_district'].queryset = sister_organization_models.Districts.objects.none()
        self.fields['permanent_thana'].queryset = sister_organization_models.Thanas.objects.none()
        self.fields['designation'].queryset = designation_models.Designations.objects.none()
        self.fields['branch'].queryset = branch_models.Branches.objects.none()
        
        


        if  'department' in self.data or 'sister_organization' in self.data:
            
            
            try:
                department_id=int(self.data.get('department'))
                sister_organization_id=int(self.data.get('sister_organization'))
                
                self.fields['designation'].queryset = designation_models.Designations.objects.filter(department__id=department_id).order_by('name_en')
                self.fields['branch'].queryset = branch_models.Branches.objects.filter(sister_organization__id=sister_organization_id).order_by('name_en')
                
                if 'present_division' in self.data  and 'present_district' in self.data:
                
                    division_id = int(self.data.get('present_division'))
                    district_id = int(self.data.get('present_district'))
                    permanent_division_id = int(self.data.get('permanent_division'))
                    permanent_district_id = int(self.data.get('permanent_district'))
                    
                    
                    self.fields['present_district'].queryset = sister_organization_models.Districts.objects.filter(division__id=division_id).order_by('name')
                    self.fields['present_thana'].queryset = sister_organization_models.Thanas.objects.filter(district__id=district_id).order_by('name')
                    self.fields['permanent_district'].queryset = sister_organization_models.Districts.objects.filter(division__id=permanent_division_id).order_by('name')
                    self.fields['permanent_thana'].queryset = sister_organization_models.Thanas.objects.filter(district__id=permanent_district_id).order_by('name')
                
              
                
            except (ValueError, TypeError):
                pass  # invalid input from the client; ignore and fallback to empty City queryset
        elif self.instance.pk:
             
                self.fields['present_district'].queryset = sister_organization_models.Districts.objects.all()
                self.fields['present_thana'].queryset = sister_organization_models.Thanas.objects.all()
                self.fields['permanent_district'].queryset = sister_organization_models.Districts.objects.all()
                self.fields['permanent_thana'].queryset = sister_organization_models.Thanas.objects.all()
                self.fields['designation'].queryset = designation_models.Designations.objects.all()
                self.fields['branch'].queryset =  branch_models.Branches.objects.all()


class MotherUserEmployeeInformationUpdateForm(forms.ModelForm):
    
    class Meta:
        model = employee_models.Employees
        fields = ('name_en','name_bn','father_name_en','father_name_bn','mother_name_en','mother_name_bn','spouse_name','gender','marital_status','blood_group','over_time','birth_date','nid','nationality','mobile','email','present_area_name','present_house_no','present_road_no','present_sector_no','present_section_no','present_division','present_district','present_thana','present_PostOffice','permanent_area_name','permanent_house_no','permanent_road_no','permanent_sector_no','permanent_section_no','permanent_division','permanent_district','permanent_thana','permanent_PostOffice','department','designation','user','employee_code','leave_approver','joining_date','grade','gross_salary','emergency_contact_no','emergency_contact_address','bank_ac','bank_name','committed_operation','comitted_production_per_hour','image','sister_organization','branch','shift_name','work_place','birth_certificate', 'rocket_number','tax','lunch_bill','remarks','Religion','salary_mode','working_place','duty_mode','ot_mode','fixed_ot_rate',)
        exclude = ('age','auto_increment_code','basic','emplyment_status',)
        labels = {
            'name_en' : "Name(English)",
            'name_bn' : "Name(Bengali)",
            'father_name_en':"Father Name(English)",
            'father_name_bn':"Father Name(Bengali)",
            'mother_name_en':"Mother Name(English)",
            'mother_name_bn':"Mother Name(Bengali)",
            'working_place':"Work Place/Salary Unit", 
            'Permanent_area_name':"Permanent Village name",
            'Present_area_name':"Present Village name",
            'duty_mode':"Duty Mode",
            'ot_mode':"OT Mode",
            'fixed_ot_rate':"Fixed OT Rate",
        }
        widgets = {
                'remarks': Textarea(attrs={'cols': 1, 'rows': 1}),
            }
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['working_place'].empty_label="--SELECT--"
        self.fields['present_division'].empty_label = "--SELECT--"
        self.fields['present_district'].empty_label = "--SELECT--"
        self.fields['permanent_division'].empty_label = "--SELECT--"
        self.fields['permanent_district'].empty_label = "--SELECT--"
        self.fields['present_thana'].empty_label = "--SELECT--"
        self.fields['permanent_thana'].empty_label = "--SELECT--"
        self.fields['department'].empty_label = "--SELECT--"
        self.fields['designation'].empty_label = "--SELECT--"
        self.fields['leave_approver'].empty_label = "--SELECT--"
        self.fields['user'].empty_label = "--SELECT--"
        self.fields['sister_organization'].empty_label = "--SELECT--"
        self.fields['branch'].empty_label = "--SELECT--"
        self.fields['shift_name'].empty_label = "--SELECT--"

        
        # self.fields['department'].queryset = department_models.Departments.objects.none()
        self.fields['branch'].queryset = branch_models.Branches.objects.none()
        
        if 'sister_organization' in self.data:
            try:
                sister_organization_id = int(self.data.get('sister_organization'))
                self.fields['branch'].queryset = branch_models.Branches.objects.filter(sister_organization__id=sister_organization_id).order_by('name_en')
            
            except (ValueError, TypeError):
                pass  # invalid input from the client; ignore and fallback to empty City queryset
        
        elif self.instance.pk:
                self.fields['branch'].queryset = branch_models.Branches.objects.all()


        self.fields['present_district'].queryset = sister_organization_models.Districts.objects.none()
        self.fields['present_thana'].queryset = sister_organization_models.Thanas.objects.none()
        self.fields['permanent_district'].queryset = sister_organization_models.Districts.objects.none()
        self.fields['permanent_thana'].queryset = sister_organization_models.Thanas.objects.none()
        self.fields['designation'].queryset = designation_models.Designations.objects.none()
        self.fields['branch'].queryset = branch_models.Branches.objects.none()
        
        


        if  'department' in self.data or 'sister_organization' in self.data:
            
            
            try:
                department_id=int(self.data.get('department'))
                sister_organization_id=int(self.data.get('sister_organization'))
                
                self.fields['designation'].queryset = designation_models.Designations.objects.filter(department__id=department_id).order_by('name_en')
                self.fields['branch'].queryset = branch_models.Branches.objects.filter(sister_organization__id=sister_organization_id).order_by('name_en')
                
                if 'present_division' in self.data  and 'present_district' in self.data:
                
                    division_id = int(self.data.get('present_division'))
                    district_id = int(self.data.get('present_district'))
                    permanent_division_id = int(self.data.get('permanent_division'))
                    permanent_district_id = int(self.data.get('permanent_district'))
                    
                    
                    self.fields['present_district'].queryset = sister_organization_models.Districts.objects.filter(division__id=division_id).order_by('name')
                    self.fields['present_thana'].queryset = sister_organization_models.Thanas.objects.filter(district__id=district_id).order_by('name')
                    self.fields['permanent_district'].queryset = sister_organization_models.Districts.objects.filter(division__id=permanent_division_id).order_by('name')
                    self.fields['permanent_thana'].queryset = sister_organization_models.Thanas.objects.filter(district__id=permanent_district_id).order_by('name')
                
              
                
            except (ValueError, TypeError):
                pass  # invalid input from the client; ignore and fallback to empty City queryset
        elif self.instance.pk:
             
                self.fields['present_district'].queryset = sister_organization_models.Districts.objects.all()
                self.fields['present_thana'].queryset = sister_organization_models.Thanas.objects.all()
                self.fields['permanent_district'].queryset = sister_organization_models.Districts.objects.all()
                self.fields['permanent_thana'].queryset = sister_organization_models.Thanas.objects.all()
                self.fields['designation'].queryset = designation_models.Designations.objects.all()
                self.fields['branch'].queryset =  branch_models.Branches.objects.all()
class SisterUserEmployeeInformationForm(forms.ModelForm):
    
    class Meta:
        model = employee_models.Employees
        fields = ('name_en','name_bn','father_name_en','father_name_bn','mother_name_en','mother_name_bn','spouse_name','gender','marital_status','blood_group','over_time','birth_date','nid','nationality','mobile','email','present_area_name','present_house_no','present_road_no','present_sector_no','present_section_no','present_division','present_district','present_thana','present_PostOffice','permanent_area_name','permanent_house_no','permanent_road_no','permanent_sector_no','permanent_section_no','permanent_division','permanent_district','permanent_thana','permanent_PostOffice','department','designation','user','employee_code','leave_approver','emplyment_status','joining_date','grade','gross_salary','emergency_contact_no','emergency_contact_address','bank_ac','bank_name','committed_operation','comitted_production_per_hour','image','branch','work_place','shift_name','birth_certificate','rocket_number','lunch_bill','tax','working_place','remarks','Religion','salary_mode','duty_mode','ot_mode','fixed_ot_rate',)
        exclude = ('age','auto_increment_code','basic')
        labels = {
            'name_en' : "Name(English)",
            'name_bn' : "Name(Bengali)",
            'father_name_en':"Father Name(English)",
            'father_name_bn':"Father Name(Bengali)",
            'mother_name_en':"Mother Name(English)",
            'mother_name_bn':"Mother Name(Bengali)",
            'working_place':"Work Place/Salary Unit", 
            'Permanent_area_name':"Permanent Village name",
            'Present_area_name':"Present Village name",
            'duty_mode':"Duty Mode",
            'ot_mode':"OT Mode",
            'fixed_ot_rate':"Fixed OT Rate",

        }
        widgets = {
                'remarks': Textarea(attrs={'cols': 1, 'rows': 1}),
            }
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        self.fields['present_division'].empty_label = "--SELECT--"
        self.fields['present_district'].empty_label = "--SELECT--"
        self.fields['permanent_division'].empty_label = "--SELECT--"
        self.fields['permanent_district'].empty_label = "--SELECT--"
        self.fields['present_thana'].empty_label = "--SELECT--"
        self.fields['permanent_thana'].empty_label = "--SELECT--"
        self.fields['department'].empty_label = "--SELECT--"
        self.fields['designation'].empty_label = "--SELECT--"
        self.fields['leave_approver'].empty_label = "--SELECT--"
        self.fields['user'].empty_label = "--SELECT--"
        self.fields['branch'].empty_label = "--SELECT--"
        self.fields['shift_name'].empty_label="--SELECT--"
        self.fields['working_place'].empty_label="--SELECT--"





        self.fields['present_district'].queryset = sister_organization_models.Districts.objects.none()
        self.fields['present_thana'].queryset = sister_organization_models.Thanas.objects.none()
        self.fields['permanent_district'].queryset = sister_organization_models.Districts.objects.none()
        self.fields['permanent_thana'].queryset = sister_organization_models.Thanas.objects.none()
        self.fields['designation'].queryset = designation_models.Designations.objects.none()
        self.fields['working_place'].queryset = working_place_models.WorkingPlace.objects.none()
        
        if 'branch' in self.data:
            try:
                branch_id=int(self.data.get('branch'))
                print('dsjfcdfjdhkj',branch_id)
                self.fields['working_place'].queryset = working_place_models.WorkingPlace.objects.filter(branch__id=branch_id)
            except (ValueError, TypeError):
                pass  # invalid input from the client; ignore and fallback to empty City queryset
            if  'department' in self.data:
                try:
                    department_id=int(self.data.get('department'))
                    
                    self.fields['designation'].queryset = designation_models.Designations.objects.filter(department__id=department_id).order_by('name_en')

                    if 'present_division' in self.data  and 'present_district' in self.data:
                    
                        division_id = int(self.data.get('present_division'))
                        district_id = int(self.data.get('present_district'))
                        permanent_division_id = int(self.data.get('permanent_division'))
                        permanent_district_id = int(self.data.get('permanent_district'))
                        
                        
                        self.fields['present_district'].queryset = sister_organization_models.Districts.objects.filter(division__id=division_id).order_by('name')
                        self.fields['present_thana'].queryset = sister_organization_models.Thanas.objects.filter(district__id=district_id).order_by('name')
                        self.fields['permanent_district'].queryset = sister_organization_models.Districts.objects.filter(division__id=permanent_division_id).order_by('name')
                        self.fields['permanent_thana'].queryset = sister_organization_models.Thanas.objects.filter(district__id=permanent_district_id).order_by('name')
                    
                
                    
                except (ValueError, TypeError):
                    pass  # invalid input from the client; ignore and fallback to empty City queryset
            elif self.instance.pk:
                
                    self.fields['present_district'].queryset = sister_organization_models.Districts.objects.all()
                    self.fields['present_thana'].queryset = sister_organization_models.Thanas.objects.all()
                    self.fields['permanent_district'].queryset = sister_organization_models.Districts.objects.all()
                    self.fields['permanent_thana'].queryset = sister_organization_models.Thanas.objects.all()
                    self.fields['designation'].queryset = designation_models.Designations.objects.all()

class SisterUserEmployeeInformationUpdateForm(forms.ModelForm):
    
    class Meta:
        model = employee_models.Employees
        fields = ('name_en','name_bn','father_name_en','father_name_bn','mother_name_en','mother_name_bn','spouse_name','gender','marital_status','blood_group','over_time','birth_date','nid','nationality','mobile','email','present_area_name','present_house_no','present_road_no','present_sector_no','present_section_no','present_division','present_district','present_thana','present_PostOffice','permanent_area_name','permanent_house_no','permanent_road_no','permanent_sector_no','permanent_section_no','permanent_division','permanent_district','permanent_thana','permanent_PostOffice','department','designation','user','employee_code','leave_approver','emplyment_status','joining_date','grade','gross_salary','emergency_contact_no','emergency_contact_address','bank_ac','bank_name','committed_operation','comitted_production_per_hour','image','branch','work_place','shift_name','birth_certificate','rocket_number','lunch_bill','tax','working_place','remarks','Religion','salary_mode','duty_mode','ot_mode','fixed_ot_rate',)
        exclude = ('age','auto_increment_code','basic')
        labels = {
            'name_en' : "Name(English)",
            'name_bn' : "Name(Bengali)",
            'father_name_en':"Father Name(English)",
            'father_name_bn':"Father Name(Bengali)",
            'mother_name_en':"Mother Name(English)",
            'mother_name_bn':"Mother Name(Bengali)",
            'working_place':"Work Place/Salary Unit", 
            'Permanent_area_name':"Permanent Village name",
            'Present_area_name':"Present Village name",
            'duty_mode':"Duty Mode",
            'ot_mode':"OT Mode",
            'fixed_ot_rate':"Fixed OT Rate",

        }
        widgets = {
                'remarks': Textarea(attrs={'cols': 1, 'rows': 1}),
            }
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        self.fields['present_division'].empty_label = "--SELECT--"
        self.fields['present_district'].empty_label = "--SELECT--"
        self.fields['permanent_division'].empty_label = "--SELECT--"
        self.fields['permanent_district'].empty_label = "--SELECT--"
        self.fields['present_thana'].empty_label = "--SELECT--"
        self.fields['permanent_thana'].empty_label = "--SELECT--"
        self.fields['department'].empty_label = "--SELECT--"
        self.fields['designation'].empty_label = "--SELECT--"
        self.fields['leave_approver'].empty_label = "--SELECT--"
        self.fields['user'].empty_label = "--SELECT--"
        self.fields['branch'].empty_label = "--SELECT--"
        self.fields['shift_name'].empty_label="--SELECT--"
        self.fields['working_place'].empty_label="--SELECT--"





        # self.fields['present_district'].queryset = sister_organization_models.Districts.objects.none()
        # self.fields['present_thana'].queryset = sister_organization_models.Thanas.objects.none()
        # self.fields['permanent_district'].queryset = sister_organization_models.Districts.objects.none()
        # self.fields['permanent_thana'].queryset = sister_organization_models.Thanas.objects.none()
        # self.fields['designation'].queryset = designation_models.Designations.objects.none()
        # self.fields['working_place'].queryset = working_place_models.WorkingPlace.objects.none()
        
        if 'branch' in self.data:
            try:
                branch_id=int(self.data.get('branch'))
                self.fields['working_place'].queryset = working_place_models.WorkingPlace.objects.filter(branch__id=branch_id)
            except (ValueError, TypeError):
                pass  # invalid input from the client; ignore and fallback to empty City queryset
        elif  'department' in self.data :
            
            
            try:
                department_id=int(self.data.get('department'))
                
                self.fields['designation'].queryset = designation_models.Designations.objects.filter(department__id=department_id).order_by('name_en')

                if 'present_division' in self.data  and 'present_district' in self.data:
                
                    division_id = int(self.data.get('present_division'))
                    district_id = int(self.data.get('present_district'))
                    permanent_division_id = int(self.data.get('permanent_division'))
                    permanent_district_id = int(self.data.get('permanent_district'))
                    
                    
                    self.fields['present_district'].queryset = sister_organization_models.Districts.objects.filter(division__id=division_id).order_by('name')
                    self.fields['present_thana'].queryset = sister_organization_models.Thanas.objects.filter(district__id=district_id).order_by('name')
                    self.fields['permanent_district'].queryset = sister_organization_models.Districts.objects.filter(division__id=permanent_division_id).order_by('name')
                    self.fields['permanent_thana'].queryset = sister_organization_models.Thanas.objects.filter(district__id=permanent_district_id).order_by('name')
                
              
                
            except (ValueError, TypeError):
                pass  # invalid input from the client; ignore and fallback to empty City queryset
        elif self.instance.pk:
             
                self.fields['present_district'].queryset = sister_organization_models.Districts.objects.all()
                self.fields['present_thana'].queryset = sister_organization_models.Thanas.objects.all()
                self.fields['permanent_district'].queryset = sister_organization_models.Districts.objects.all()
                self.fields['permanent_thana'].queryset = sister_organization_models.Thanas.objects.all()
                self.fields['designation'].queryset = designation_models.Designations.objects.all()




class BranchUserEmployeeInformationForm(forms.ModelForm):
    
    class Meta:
        model = employee_models.Employees

        fields = ('name_en','name_bn','father_name_en','father_name_bn','mother_name_en','mother_name_bn','spouse_name','gender','marital_status','blood_group','over_time','birth_date','nid','nationality','mobile','email','present_area_name','present_house_no','present_road_no','present_sector_no','present_section_no','present_division','present_district','present_thana','present_PostOffice','permanent_area_name','permanent_house_no','permanent_road_no','permanent_sector_no','permanent_section_no','permanent_division','permanent_district','permanent_thana','permanent_PostOffice','department','designation','user','employee_code','leave_approver','emplyment_status','joining_date','grade','gross_salary','emergency_contact_no','emergency_contact_address','bank_ac','bank_name','committed_operation','comitted_production_per_hour','image','work_place','shift_name','birth_certificate','rocket_number','working_place','tax','lunch_bill','remarks','Religion','salary_mode','duty_mode','ot_mode','fixed_ot_rate',)

        exclude = ('age','auto_increment_code','basic')
        labels = {
            'name_en' : "Name(English)",
            'name_bn' : "Name(Bengali)",
            'father_name_en':"Father Name(English)",
            'father_name_bn':"Father Name(Bengali)",
            'mother_name_en':"Mother Name(English)",
            'mother_name_bn':"Mother Name(Bengali)",
            'working_place':"Work Place/Salary Unit",
            'Permanent_area_name' : "Permanent Village name",
            'Present_area_name' : "Present Village name",
            'duty_mode':"Duty Mode",
            'ot_mode':"OT Mode",
            'fixed_ot_rate':"Fixed OT Rate",
                      

        }
        widgets = {
                'remarks': Textarea(attrs={'cols': 1, 'rows': 1}),
            }
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        self.fields['present_division'].empty_label = "--SELECT--"
        self.fields['present_district'].empty_label = "--SELECT--"
        self.fields['permanent_division'].empty_label = "--SELECT--"
        self.fields['permanent_district'].empty_label = "--SELECT--"
        self.fields['present_thana'].empty_label = "--SELECT--"
        self.fields['permanent_thana'].empty_label = "--SELECT--"
        self.fields['department'].empty_label = "--SELECT--"
        self.fields['designation'].empty_label = "--SELECT--"
        self.fields['leave_approver'].empty_label = "--SELECT--"
        self.fields['user'].empty_label = "--SELECT--"
        self.fields['shift_name'].empty_label="--SELECT--"
        self.fields['working_place'].empty_label="--SELECT--"
       
       





        self.fields['present_district'].queryset = sister_organization_models.Districts.objects.none()
        self.fields['present_thana'].queryset = sister_organization_models.Thanas.objects.none()
        self.fields['permanent_district'].queryset = sister_organization_models.Districts.objects.none()
        self.fields['permanent_thana'].queryset = sister_organization_models.Thanas.objects.none()
        self.fields['designation'].queryset = designation_models.Designations.objects.none()
        
        


        if  'department' in self.data:
            
            
            try:
                department_id=int(self.data.get('department'))
                self.fields['designation'].queryset = designation_models.Designations.objects.filter(department__id=department_id).order_by('name_en')
                
                if 'present_division' in self.data  and 'present_district' in self.data:
                
                    division_id = int(self.data.get('present_division'))
                    district_id = int(self.data.get('present_district'))
                    permanent_division_id = int(self.data.get('permanent_division'))
                    permanent_district_id = int(self.data.get('permanent_district'))
                    
                    
                    self.fields['present_district'].queryset = sister_organization_models.Districts.objects.filter(division__id=division_id).order_by('name')
                    self.fields['present_thana'].queryset = sister_organization_models.Thanas.objects.filter(district__id=district_id).order_by('name')
                    self.fields['permanent_district'].queryset = sister_organization_models.Districts.objects.filter(division__id=permanent_division_id).order_by('name')
                    self.fields['permanent_thana'].queryset = sister_organization_models.Thanas.objects.filter(district__id=permanent_district_id).order_by('name')
                
              
                
            except (ValueError, TypeError):
                pass  # invalid input from the client; ignore and fallback to empty City queryset
        elif self.instance.pk:
             
                self.fields['present_district'].queryset = sister_organization_models.Districts.objects.all()
                self.fields['present_thana'].queryset = sister_organization_models.Thanas.objects.all()
                self.fields['permanent_district'].queryset = sister_organization_models.Districts.objects.all()
                self.fields['permanent_thana'].queryset = sister_organization_models.Thanas.objects.all()
                self.fields['designation'].queryset = designation_models.Designations.objects.all()
class BranchUserUpdateEmployeeInformationForm(forms.ModelForm):
    
    class Meta:
        model = employee_models.Employees
        fields = ('name_en','name_bn','father_name_en','father_name_bn','rocket_number','mother_name_en','mother_name_bn','spouse_name','gender','marital_status','blood_group','over_time','birth_date','nid','nationality','mobile','email','present_area_name','present_house_no','present_road_no','present_sector_no','present_section_no','present_division','present_district','present_thana','present_PostOffice','permanent_area_name','permanent_house_no','permanent_road_no','permanent_sector_no','permanent_section_no','permanent_division','permanent_district','permanent_thana','permanent_PostOffice','department','designation','user','employee_code','leave_approver','joining_date','grade','gross_salary','emergency_contact_no','emergency_contact_address','bank_ac','bank_name','committed_operation','comitted_production_per_hour','image','work_place','shift_name','birth_certificate','working_place','tax','lunch_bill','remarks','Religion','salary_mode','duty_mode','ot_mode','fixed_ot_rate',)
        exclude = ('age','auto_increment_code','basic','emplyment_status',)
        labels = {
            'name_en' : "Name(English)",
            'name_bn' : "Name(Bengali)",
            'father_name_en':"Father Name(English)",
            'father_name_bn':"Father Name(Bengali)",
            'mother_name_en':"Mother Name(English)",
            'mother_name_bn':"Mother Name(Bengali)",
            'working_place':"Work Place/Salary Unit",
            'Permanent_area_name':"Permanent Village name",
            'Present_area_name':"Present Village name",
            'duty_mode':"Duty Mode",
            'ot_mode':"OT Mode",
            'fixed_ot_rate':"Fixed OT Rate",
        }
        widgets = {
                'remarks': Textarea(attrs={'cols': 1, 'rows': 1}),
            }
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        self.fields['present_division'].empty_label = "--SELECT--"
        self.fields['present_district'].empty_label = "--SELECT--"
        self.fields['permanent_division'].empty_label = "--SELECT--"
        self.fields['permanent_district'].empty_label = "--SELECT--"
        self.fields['present_thana'].empty_label = "--SELECT--"
        self.fields['permanent_thana'].empty_label = "--SELECT--"
        self.fields['department'].empty_label = "--SELECT--"
        self.fields['designation'].empty_label = "--SELECT--"
        self.fields['leave_approver'].empty_label = "--SELECT--"
        self.fields['user'].empty_label = "--SELECT--"
        self.fields['shift_name'].empty_label="--SELECT--"
        self.fields['working_place'].empty_label="--SELECT--"

       
       





        self.fields['present_district'].queryset = sister_organization_models.Districts.objects.none()
        self.fields['present_thana'].queryset = sister_organization_models.Thanas.objects.none()
        self.fields['permanent_district'].queryset = sister_organization_models.Districts.objects.none()
        self.fields['permanent_thana'].queryset = sister_organization_models.Thanas.objects.none()
        self.fields['designation'].queryset = designation_models.Designations.objects.all()
        
        


        if  'department' in self.data:
            
            
            try:
                department_id=int(self.data.get('department'))
                self.fields['designation'].queryset = designation_models.Designations.objects.filter(department__id=department_id).order_by('name_en')
                
                if 'present_division' in self.data  and 'present_district' in self.data:
                
                    division_id = int(self.data.get('present_division'))
                    district_id = int(self.data.get('present_district'))
                    permanent_division_id = int(self.data.get('permanent_division'))
                    permanent_district_id = int(self.data.get('permanent_district'))
                    
                    
                    self.fields['present_district'].queryset = sister_organization_models.Districts.objects.filter(division__id=division_id).order_by('name')
                    self.fields['present_thana'].queryset = sister_organization_models.Thanas.objects.filter(district__id=district_id).order_by('name')
                    self.fields['permanent_district'].queryset = sister_organization_models.Districts.objects.filter(division__id=permanent_division_id).order_by('name')
                    self.fields['permanent_thana'].queryset = sister_organization_models.Thanas.objects.filter(district__id=permanent_district_id).order_by('name')
                
              
                
            except (ValueError, TypeError):
                pass  # invalid input from the client; ignore and fallback to empty City queryset
        elif self.instance.pk:
             
                self.fields['present_district'].queryset = sister_organization_models.Districts.objects.all()
                self.fields['present_thana'].queryset = sister_organization_models.Thanas.objects.all()
                self.fields['permanent_district'].queryset = sister_organization_models.Districts.objects.all()
                self.fields['permanent_thana'].queryset = sister_organization_models.Thanas.objects.all()
                self.fields['designation'].queryset = designation_models.Designations.objects.all()
        
class EmployeeSkillsCreateForm(forms.ModelForm):
    
    class Meta:
        model = employee_models.EmployeeSkills
        fields = '__all__'
        exclude = ('mother_organization','sister_organization','branch',)
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['skills'].empty_label = "--SELECT--"
        self.fields['efficiency'].required=True
        self.fields['skills'].queryset = skills_models.Skills.objects.all()
        self.fields['process'].queryset = skills_models.SkillProcess.objects.all()
#this formset use update and create for employee skills
EmployeeSkillsFormset = formset_factory(EmployeeSkillsCreateForm)       
        

EmployeeExperienceFormset = modelformset_factory(employee_models.EmployeeExperiences, fields ='__all__',exclude=('employee',))
EmployeeEduactionFormset = modelformset_factory(employee_models.EmployeeEducations, fields ='__all__',exclude=('employee',),widgets = {},extra=1)
EmployeeExperienceUpdateFormset = modelformset_factory(employee_models.EmployeeExperiences, fields ='__all__',exclude=('employee',),widgets = {},extra=0)
EmployeeEduactionUpdateFormset = modelformset_factory(employee_models.EmployeeEducations, fields ='__all__',exclude=('employee',),widgets = {},extra=0)
EmployeeSkillsUpadteFormset=modelformset_factory(employee_models.EmployeeSkills, fields ='__all__',exclude=('employee',),extra=1)


class SisterAdminSearchEmployeeForms(forms.ModelForm):
    class Meta:
        model = employee_models.Employees
        
        fields = ('branch',)
 
    def __init__(self, *args, **kwargs):
        
        super().__init__(*args, **kwargs)
        self.fields['branch'].empty_label = "--SELECT--"

class MotherAdminSearchEmployeeForms(forms.ModelForm):
    class Meta:
        model = employee_models.Employees
        
        fields = ('sister_organization', 'branch')
 
    def __init__(self, *args, **kwargs):
        
        super().__init__(*args, **kwargs)

        self.fields['sister_organization'].empty_label = "--SELECT--"
        self.fields['branch'].empty_label = "--SELECT--"

        self.fields['branch'].queryset = branch_models.Branches.objects.none()
        
        if 'sister_organization' in self.data:
            try:
                sister_organization_id = int(self.data.get('sister_organization'))
                self.fields['branch'].queryset = branch_models.Branches.objects.filter(sister_organization__id=sister_organization_id).order_by('name_en')
            
            except (ValueError, TypeError):
                pass  # invalid input from the client; ignore and fallback to empty City queryset
        
        elif self.instance.pk:
                self.fields['branch'].queryset = branch_models.Branches.objects.all()


class SuperAdminSearchEmployeeForms(forms.ModelForm):
    class Meta:
        model = employee_models.Employees
        
        fields = ('mother_organization','sister_organization', 'branch')
 
    def __init__(self, *args, **kwargs):
        
        super().__init__(*args, **kwargs)

        self.fields['mother_organization'].empty_label = "--SELECT--"
        self.fields['sister_organization'].empty_label = "--SELECT--"
        self.fields['branch'].empty_label = "--SELECT--"

        self.fields['mother_organization'].queryset = mother_organization_models.MotherOrganizations.objects.all()

        self.fields['sister_organization'].queryset = sister_organization_models.SisterOrganizations.objects.none()
        self.fields['branch'].queryset = branch_models.Branches.objects.none()
        
        if 'mother_organization' in self.data and 'sister_organization' in self.data:
            try:
                mother_organization_id = int(self.data.get('mother_organization'))
                sister_organization_id = int(self.data.get('sister_organization'))

                self.fields['sister_organization'].queryset = sister_organization_models.SisterOrganizations.objects.filter(mother_organization__id=mother_organization_id).order_by('name_en')
                self.fields['branch'].queryset = branch_models.Branches.objects.filter(sister_organization__id=sister_organization_id).order_by('name_en')
            
            except (ValueError, TypeError):
                pass  # invalid input from the client; ignore and fallback to empty City queryset
        
        elif self.instance.pk:
                self.fields['branch'].queryset = branch_models.Branches.objects.all()
                
class SuperUserLefteeSheetCreateForm(forms.ModelForm):

    class Meta:
        model = employee_models.LefteeSheet
        fields = ('mother_organization','sister_organization','branch','department', 'designation', 'employee', 'process', 'number_of_days',)
        
    
    def __init__(self, *args, **kwargs):
        
        super().__init__(*args, **kwargs)
        
        self.fields['sister_organization'].required = True
        self.fields['branch'].required = True
        self.fields['department'].required = False
        self.fields['designation'].required = False
        self.fields['employee'].required = False
        self.fields['employee'].empty_label = "--SELECT--"
        
        self.fields['mother_organization'].empty_label = "--SELECT--"
        self.fields['sister_organization'].empty_label = "--SELECT--"
        self.fields['branch'].empty_label = "--SELECT--"
        self.fields['department'].empty_label = "--SELECT--"
        self.fields['designation'].empty_label = "--SELECT--"
        
        self.fields['mother_organization'].queryset = mother_organization_models.MotherOrganizations.objects.all()
        self.fields['sister_organization'].queryset = sister_organization_models.SisterOrganizations.objects.none()
        self.fields['branch'].queryset = branch_models.Branches.objects.none()
        self.fields['department'].queryset = department_models.Departments.objects.none()
        self.fields['designation'].queryset = designation_models.Designations.objects.none()
        self.fields['employee'].queryset = employee_models.Employees.objects.none()
        
        if 'mother_organization' in self.data and 'sister_organization' in self.data and 'branch' in self.data and 'department' in self.data and 'designation' in self.data:
            try:
                mother_organization_id = int(self.data.get('mother_organization'))
                sister_organization_id = int(self.data.get('sister_organization'))
                branch_id = int(self.data.get('branch'))
                if self.data.get('department'):
                    department_id = int(self.data.get('department'))
                
                if self.data.get('designation'):
                    designation_id = int(self.data.get('designation'))
                
                self.fields['sister_organization'].queryset = sister_organization_models.SisterOrganizations.objects.filter(mother_organization__id=mother_organization_id).order_by('name_en')
                self.fields['branch'].queryset = branch_models.Branches.objects.filter(sister_organization__id=sister_organization_id).order_by('name_en')
                self.fields['department'].queryset = department_models.Departments.objects.filter(branch__id=branch_id).order_by('name_en')
                
                if self.data.get('department'):
                    self.fields['designation'].queryset = designation_models.Designations.objects.filter(department__id=department_id).order_by('name_en')
                if self.data.get('designation'):
                    self.fields['employee'].queryset = employee_models.Employees.objects.filter(designation__id=designation_id).order_by('name_en')
            except (ValueError, TypeError):
                pass  # invalid input from the client; ignore and fallback to empty City queryset
        
        elif self.instance.pk:
                self.fields['branch'].queryset = branch_models.Branches.objects.all()
    

class MotherAdminLefteeSheetCreateForm(forms.ModelForm):

    class Meta:
        model = employee_models.LefteeSheet
        fields = ('sister_organization','branch','department', 'designation', 'employee', 'process', 'number_of_days',)
        
    
    def __init__(self, *args, **kwargs):
        
        super().__init__(*args, **kwargs)
        
        self.fields['sister_organization'].required = True
        self.fields['branch'].required = True
        self.fields['department'].required = True
        self.fields['designation'].required = True
        self.fields['employee'].required = True
        
        self.fields['sister_organization'].empty_label = "--SELECT--"
        self.fields['branch'].empty_label = "--SELECT--"
        self.fields['department'].empty_label = "--SELECT--"
        self.fields['designation'].empty_label = "--SELECT--"
        self.fields['employee'].empty_label = "--SELECT--"
        
        self.fields['sister_organization'].queryset = sister_organization_models.SisterOrganizations.objects.none()
        self.fields['branch'].queryset = branch_models.Branches.objects.none()
        self.fields['department'].queryset = department_models.Departments.objects.none()
        self.fields['designation'].queryset = designation_models.Designations.objects.none()
        self.fields['employee'].queryset = employee_models.Employees.objects.none()
        
        if 'sister_organization' in self.data and 'branch' in self.data and 'department' in self.data and 'designation' in self.data:
            try:
                sister_organization_id = int(self.data.get('sister_organization'))
                branch_id = int(self.data.get('branch'))
                department_id = int(self.data.get('department'))
                designation_id = int(self.data.get('designation'))
                
                self.fields['branch'].queryset = branch_models.Branches.objects.filter(sister_organization__id=sister_organization_id).order_by('name_en')
                self.fields['department'].queryset = department_models.Departments.objects.filter(branch__id=branch_id).order_by('name_en')
                self.fields['designation'].queryset = designation_models.Designations.objects.filter(department__id=department_id).order_by('name_en')
                self.fields['employee'].queryset = employee_models.Employees.objects.filter(designation__id=designation_id).order_by('name_en')

            except (ValueError, TypeError):
                pass  # invalid input from the client; ignore and fallback to empty City queryset
        
        elif self.instance.pk:
                self.fields['branch'].queryset = branch_models.Branches.objects.all()
                

class SisterAdminLefteeSheetCreateForm(forms.ModelForm):

    class Meta:
        model = employee_models.LefteeSheet
        fields = ('branch','department', 'designation', 'employee', 'process', 'number_of_days',)
        
    
    def __init__(self, *args, **kwargs):
        
        super().__init__(*args, **kwargs)
        
        self.fields['branch'].required = True
        self.fields['department'].required = False
        self.fields['designation'].required = False
        self.fields['employee'].required = False
        
        self.fields['branch'].empty_label = "--SELECT--"
        self.fields['department'].empty_label = "--SELECT--"
        self.fields['designation'].empty_label = "--SELECT--"
        self.fields['employee'].empty_label = "--SELECT--"
        
        self.fields['branch'].queryset = branch_models.Branches.objects.none()
        # self.fields['department'].queryset = department_models.Departments.objects.none()
        # self.fields['designation'].queryset = designation_models.Designations.objects.none()
        # self.fields['employee'].queryset = employee_models.Employees.objects.none()
        
        if 'branch' in self.data and 'department' in self.data and 'designation' in self.data:
            try:
                branch_id = int(self.data.get('branch'))
                department_id = int(self.data.get('department'))
                designation_id = int(self.data.get('designation'))
                
                self.fields['department'].queryset = department_models.Departments.objects.filter(branch__id=branch_id).order_by('name_en')
                self.fields['designation'].queryset = designation_models.Designations.objects.filter(department__id=department_id).order_by('name_en')
                self.fields['employee'].queryset = employee_models.Employees.objects.filter(branch__id=branch_id).order_by('name_en')

            except (ValueError, TypeError):
                pass  # invalid input from the client; ignore and fallback to empty City queryset
        
        elif self.instance.pk:
                self.fields['branch'].queryset = branch_models.Branches.objects.all()
                

class BranchAdminLefteeSheetCreateForm(forms.ModelForm):

    class Meta:
        model = employee_models.LefteeSheet
        fields = ('department', 'designation', 'employee', 'process', 'number_of_days',)
        
    
    def __init__(self, *args, **kwargs):
        
        super().__init__(*args, **kwargs)
        
        self.fields['department'].required = False
        self.fields['designation'].required = False
        self.fields['employee'].required = False
        
        self.fields['department'].empty_label = "--SELECT--"
        self.fields['designation'].empty_label = "--SELECT--"
        self.fields['employee'].empty_label = "--SELECT--"
        
        self.fields['department'].queryset = department_models.Departments.objects.none()
        self.fields['designation'].queryset = designation_models.Designations.objects.none()
        self.fields['employee'].queryset = employee_models.Employees.objects.none()
        
        if 'department' in self.data and 'designation' in self.data:
            try:
                department_id = int(self.data.get('department'))
                designation_id = int(self.data.get('designation'))
                
                self.fields['designation'].queryset = designation_models.Designations.objects.filter(department__id=department_id).order_by('name_en')
                self.fields['employee'].queryset = employee_models.Employees.objects.filter(designation__id=designation_id).order_by('name_en')

            except (ValueError, TypeError):
                pass  # invalid input from the client; ignore and fallback to empty City queryset
        
        elif self.instance.pk:
                self.fields['branch'].queryset = branch_models.Branches.objects.all()


class MotherUserLefteeSheetCreateForm(forms.ModelForm):

    class Meta:
        model = employee_models.LefteeSheet
        fields = ('sister_organization','branch','department', 'designation', 'employee', 'process', 'number_of_days',)
        exclude = ('mother_organization',)
    
    def __init__(self, *args, **kwargs):
        
        super().__init__(*args, **kwargs)
        
        self.fields['sister_organization'].required = True
        self.fields['branch'].required = True
        self.fields['department'].required = False
        self.fields['designation'].required = False
        self.fields['employee'].required = False
        self.fields['employee'].empty_label = "--SELECT--"
        
        self.fields['sister_organization'].empty_label = "--SELECT--"
        self.fields['branch'].empty_label = "--SELECT--"
        self.fields['department'].empty_label = "--SELECT--"
        self.fields['designation'].empty_label = "--SELECT--"
        

        self.fields['sister_organization'].queryset = sister_organization_models.SisterOrganizations.objects.all()
        self.fields['branch'].queryset = branch_models.Branches.objects.none()
        self.fields['department'].queryset = department_models.Departments.objects.none()
        self.fields['designation'].queryset = designation_models.Designations.objects.none()
        self.fields['employee'].queryset = employee_models.Employees.objects.none()
        
        if 'sister_organization' in self.data and 'branch' in self.data and 'department' in self.data and 'designation' in self.data:
            try:
                sister_organization_id = int(self.data.get('sister_organization'))
                branch_id = int(self.data.get('branch'))
                if self.data.get('department'):
                    department_id = int(self.data.get('department'))
                
                if self.data.get('designation'):
                    designation_id = int(self.data.get('designation'))
                
                self.fields['branch'].queryset = branch_models.Branches.objects.filter(sister_organization__id=sister_organization_id).order_by('name_en')
                self.fields['department'].queryset = department_models.Departments.objects.filter(branch__id=branch_id).order_by('name_en')
                
                if self.data.get('department'):
                    self.fields['designation'].queryset = designation_models.Designations.objects.filter(department__id=department_id).order_by('name_en')
                if self.data.get('designation'):
                    self.fields['employee'].queryset = employee_models.Employees.objects.filter(designation__id=designation_id).order_by('name_en')
            except (ValueError, TypeError):
                pass  # invalid input from the client; ignore and fallback to empty City queryset
        
        elif self.instance.pk:
                self.fields['branch'].queryset = branch_models.Branches.objects.all()
class YearMonthWiseForm(forms.Form):
    month = forms.ChoiceField(choices=choices.select_month)
    year = forms.ChoiceField(choices=choices.CHOICES_LEFTEE)

class EmployeeMentStatus(forms.Form):
    status=forms.ChoiceField(choices=choices.employment_status)


class EmployeeResingStatus(forms.Form):
    employment_type=forms.ChoiceField(choices=choices.employment_type)
    date = forms.DateField(required = True, widget=DateInput(attrs={'type':'date'}))
    application_date = forms.DateField(required = True, widget=DateInput(attrs={'type':'date'}),label="Application Date" )


class NewGradeUpload(forms.Form):
    file = forms.FileField()



class EmployeeUpdateSkillsForm(forms.ModelForm):
    class Meta:
        model = employee_models.EmployeeSkills
        exclude = ('employee',)

class ChangeUserProfilePicture(forms.ModelForm):
    class Meta:
        model = user_models.Users
        fields = ('image',)
        labels = {
            'image': "Upload Image"
        }