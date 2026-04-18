from django import forms
from payroll_app.models import benefites_models,promotion_models
from hr_app.models import department_models,employee_models,designation_models
from django.utils.translation import gettext_lazy as _
from django.forms import modelformset_factory,formset_factory
from mother_organization_app.models import branch_models, mother_organization_models, sister_organization_models
from attendance_app.models import working_shift_setup_models

class SuperUserPromotionForm(forms.ModelForm):
    mother_organization=forms.ModelChoiceField(queryset= mother_organization_models.MotherOrganizations.objects.all(),required=True)
    sister_organization=forms.ModelChoiceField(queryset= sister_organization_models.SisterOrganizations.objects.all(),required=True)
    branch=forms.ModelChoiceField(queryset=branch_models.Branches.objects.all(),required=True )
    class Meta:
        model = promotion_models.Promotions
        fields = ('employee',)
    

    def __init__(self, *args, **kwargs):

        super().__init__(*args, **kwargs)

        self.fields['mother_organization'].empty_label = "--SELECT--"
        self.fields['sister_organization'].empty_label = "--SELECT--"
        self.fields['branch'].empty_label = "--SELECT--"
        self.fields['employee'].empty_label = "--SELECT--"

        self.fields['mother_organization'].queryset = mother_organization_models.MotherOrganizations.objects.all()

        self.fields['sister_organization'].queryset = sister_organization_models.SisterOrganizations.objects.none()
        self.fields['branch'].queryset = branch_models.Branches.objects.none()
        self.fields['employee'].queryset = employee_models.Employees.objects.none()
        
        if 'mother_organization' in self.data and 'sister_organization' in self.data and 'branch'in self.data:
            try:
                mother_organization_id = int(self.data.get('mother_organization'))
                sister_organization_id = int(self.data.get('sister_organization'))
                branch_id = int(self.data.get('branch'))

                self.fields['sister_organization'].queryset = sister_organization_models.SisterOrganizations.objects.filter(mother_organization__id=mother_organization_id).order_by('name_en')
                self.fields['branch'].queryset = branch_models.Branches.objects.filter(sister_organization__id=sister_organization_id).order_by('name_en')
                self.fields['employee'].queryset = employee_models.Employees.objects.filter(branch__id=branch_id).order_by('name_en')
            
            except (ValueError, TypeError):
                pass  # invalid input from the client; ignore and fallback to empty City queryset
        
        elif self.instance.pk:
                self.fields['branch'].queryset = branch_models.Branches.objects.all()


class PromotionForm(forms.ModelForm):
    class Meta:
        model = promotion_models.Promotions
        fields = ('new_designation','new_department','new_gross_salary','applicable_date',)
        
    def __init__(self, *args, **kwargs):
        super(PromotionForm, self).__init__(*args, **kwargs)
        self.fields['new_designation'].required = False

    # def __init__(self, *args, **kwargs):

    #     super().__init__(*args, **kwargs)

    #     self.fields['new_designation'].empty_label = "--SELECT--"

class DateInput(forms.DateInput):
    input_type = 'date'
class BranchUserUpdateEmployeeInformationForm(forms.ModelForm):
    applicable_date = forms.DateField(required = True, widget=DateInput(attrs={'type':'date'}))
    class Meta:
        model = employee_models.Employees
        fields=('shift_name','leave_approver','working_place','over_time','department','designation','applicable_date')
        exclude = ('age','auto_increment_code','basic','emplyment_status','name_en','name_bn','father_name_en','father_name_bn','rocket_number','mother_name_en','mother_name_bn','spouse_name','gender','marital_status','blood_group','birth_date','nid','nationality','mobile','email','present_area_name','present_house_no','present_road_no','present_sector_no','present_section_no','present_division','present_district','present_thana','present_PostOffice','permanent_area_name','permanent_house_no','permanent_road_no','permanent_sector_no','permanent_section_no','permanent_division','permanent_district','permanent_thana','permanent_PostOffice','user','employee_code','joining_date','grade','emergency_contact_no','emergency_contact_address','bank_ac','bank_name','committed_operation','comitted_production_per_hour','image','work_place','birth_certificate','attendance_without_salary_status','tax','lunch_bill')
    
        labels = {
            'working_place':"Working Place",
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['department'].empty_label = "--SELECT--"
        self.fields['designation'].empty_label = "--SELECT--"
        self.fields['leave_approver'].empty_label = "--SELECT--"
        self.fields['shift_name'].empty_label="--SELECT--"
        self.fields['working_place'].empty_label="--SELECT--"
        self.fields['designation'].queryset = designation_models.Designations.objects.all()
        if  'department' in self.data:
            try:
                department_id=int(self.data.get('department'))
                self.fields['designation'].queryset = designation_models.Designations.objects.filter(department__id=department_id).order_by('name_en')
            except (ValueError, TypeError):
                pass  # invalid input from the client; ignore and fallback to empty City queryset
        elif self.instance.pk:
                self.fields['designation'].queryset = designation_models.Designations.objects.all()


class SuperUserUpdateEmployeeInformationForm(forms.ModelForm):
    applicable_date = forms.DateField(required = True, widget=DateInput(attrs={'type':'date'}))
    class Meta:
        model = employee_models.Employees
        fields=('shift_name','leave_approver','working_place','over_time','department','designation','applicable_date','mother_organization','sister_organization','branch')
        exclude = ('age','auto_increment_code','basic','emplyment_status','name_en','name_bn','father_name_en','father_name_bn','rocket_number','mother_name_en','mother_name_bn','spouse_name','gender','marital_status','blood_group','birth_date','nid','nationality','mobile','email','present_area_name','present_house_no','present_road_no','present_sector_no','present_section_no','present_division','present_district','present_thana','present_PostOffice','permanent_area_name','permanent_house_no','permanent_road_no','permanent_sector_no','permanent_section_no','permanent_division','permanent_district','permanent_thana','permanent_PostOffice','user','employee_code','joining_date','grade','emergency_contact_no','emergency_contact_address','bank_ac','bank_name','committed_operation','comitted_production_per_hour','image','work_place','birth_certificate','attendance_without_salary_status','tax','lunch_bill')
        labels = {
            'working_place':"Working Place",
        }
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        

        self.fields['leave_approver'].empty_label = "--SELECT--"
    

        self.fields['mother_organization'].empty_label = "--SELECT--"
        self.fields['sister_organization'].empty_label = "--SELECT--"
        self.fields['branch'].empty_label = "--SELECT--"        
        self.fields['department'].empty_label = "--SELECT--"
        self.fields['designation'].empty_label = "--SELECT--"
        self.fields['shift_name'].empty_label = "--SELECT--"
        
       
        #self.fields['sister_organization'].queryset = sister_organization_models.SisterOrganizations.objects.none()
        # self.fields['branch'].queryset = branch_models.Branches.objects.none()
        # self.fields['shift_name'].queryset = working_shift_setup_models.WorkingShiftSetup.objects.none()
        # self.fields['department'].queryset = department_models.Departments.objects.none()
        # self.fields['leave_approver'].queryset = employee_models.Employees.objects.none()
        if 'mother_organization' in self.data and 'sister_organization' in self.data and 'branch' in self.data:
            try:
                mother_organization_id = int(self.data.get('mother_organization'))
                sister_organization_id = int(self.data.get('sister_organization'))
                branch_id = int(self.data.get('branch'))

                self.fields['sister_organization'].queryset = sister_organization_models.SisterOrganizations.objects.filter(mother_organization__id=mother_organization_id).order_by('name_en')
                self.fields['branch'].queryset = branch_models.Branches.objects.filter(sister_organization__id=sister_organization_id).order_by('name_en')
                self.fields['department'].queryset = department_models.Departments.objects.filter(branch__id=branch_id).order_by('name_en')
                self.fields['shift_name'].queryset = working_shift_setup_models.WorkingShiftSetup.objects.filter(branch__id=branch_id).order_by('shift_name')
                # self.fields['leave_approver'].queryset =employee_models.Employees.objects.filter(branch__id=branch_id).order_by('name_en')
            except (ValueError, TypeError):
                pass  # invalid input from the client; ignore and fallback to empty City queryset
        
        elif self.instance.pk:
                self.fields['branch'].queryset = branch_models.Branches.objects.all()
        # self.fields['designation'].queryset = designation_models.Designations.objects.none()
        if  'department' in self.data:
            try:
                department_id=int(self.data.get('department'))
                self.fields['designation'].queryset = designation_models.Designations.objects.filter(department__id=department_id).order_by('name_en')
            except (ValueError, TypeError):
                pass  # invalid input from the client; ignore and fallback to empty City queryset
        elif self.instance.pk:
             self.fields['designation'].queryset = designation_models.Designations.objects.all()
        # self.fields['department'].empty_label = "--SELECT--"
        # self.fields['mother_organization'].empty_label = "--SELECT--"
        # self.fields['sister_organization'].empty_label = "--SELECT--"
        # self.fields['branch'].empty_label = "--SELECT--"
        # self.fields['designation'].empty_label = "--SELECT--"
        # self.fields['leave_approver'].empty_label = "--SELECT--"
        # self.fields['shift_name'].empty_label="--SELECT--"
        # self.fields['working_place'].empty_label="--SELECT--"
        # # self.fields['designation'].required = False
        # if 'mother_organization' in self.data and 'sister_organization' in self.data and 'branch' in self.data and 'department' in self.data:
        #     try:
        #         mother_organization_id = int(self.data.get('mother_organization'))
        #         sister_organization_id = int(self.data.get('sister_organization'))
        #         branch_id = int(self.data.get('branch'))
        #         department_id=int(self.data.get('department'))
        #         self.fields['sister_organization'].queryset = sister_organization_models.SisterOrganizations.objects.filter(mother_organization__id=mother_organization_id).order_by('name_en')
        #         self.fields['branch'].queryset = branch_models.Branches.objects.filter(sister_organization__id=sister_organization_id).order_by('name_en')
        #         self.fields['department'].queryset = department_models.Departments.objects.filter(branch__id=branch_id).order_by('name_en')
        #         self.fields['designation'].queryset = designation_models.Designations.objects.filter(department__id=department_id).order_by('name_en')
        #         self.fields['shift_name'].queryset = working_shift_setup_models.WorkingShiftSetup.objects.filter(branch__id=branch_id).order_by('shift_name')

        #     except (ValueError, TypeError):
        #         pass  # invalid input from the client; ignore and fallback to empty City queryset
        
        # elif self.instance.pk:
        #         self.fields['branch'].queryset = branch_models.Branches.objects.all()

        # self.fields['designation'].queryset = designation_models.Designations.objects.none()



class SisterAdminUpdateEmployeeInformationForm(forms.ModelForm):
    applicable_date = forms.DateField(required = True, widget=DateInput(attrs={'type':'date'}))
    class Meta:
        model = employee_models.Employees
        fields=('shift_name','leave_approver','working_place','over_time','department','designation','applicable_date','branch')
        exclude = ('age','auto_increment_code','basic','emplyment_status','name_en','name_bn','father_name_en','father_name_bn','rocket_number','mother_name_en','mother_name_bn','spouse_name','gender','marital_status','blood_group','birth_date','nid','nationality','mobile','email','present_area_name','present_house_no','present_road_no','present_sector_no','present_section_no','present_division','present_district','present_thana','present_PostOffice','permanent_area_name','permanent_house_no','permanent_road_no','permanent_sector_no','permanent_section_no','permanent_division','permanent_district','permanent_thana','permanent_PostOffice','user','employee_code','joining_date','grade','emergency_contact_no','emergency_contact_address','bank_ac','bank_name','committed_operation','comitted_production_per_hour','image','work_place','birth_certificate','attendance_without_salary_status','tax','lunch_bill','sister_organization','mother_organization')
        labels = {
            'working_place':"Working Place",
        }
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        

        self.fields['leave_approver'].empty_label = "--SELECT--"
    

        # self.fields['mother_organization'].empty_label = "--SELECT--"
        # self.fields['sister_organization'].empty_label = "--SELECT--"
        self.fields['branch'].empty_label = "--SELECT--"        
        self.fields['department'].empty_label = "--SELECT--"
        self.fields['designation'].empty_label = "--SELECT--"
        self.fields['shift_name'].empty_label = "--SELECT--"
        
       
        #self.fields['sister_organization'].queryset = sister_organization_models.SisterOrganizations.objects.none()
        # self.fields['branch'].queryset = branch_models.Branches.objects.none()
        # self.fields['shift_name'].queryset = working_shift_setup_models.WorkingShiftSetup.objects.none()
        # self.fields['department'].queryset = department_models.Departments.objects.none()
        # self.fields['leave_approver'].queryset = employee_models.Employees.objects.none()
        if 'branch' in self.data:
            try:
               #
                branch_id = int(self.data.get('branch'))

                #self.fields['sister_organization'].queryset = sister_organization_models.SisterOrganizations.objects.filter(mother_organization__id=mother_organization_id).order_by('name_en')
                #self.fields['branch'].queryset = branch_models.Branches.objects.filter(sister_organization__id=sister_organization_id).order_by('name_en')
                self.fields['department'].queryset = department_models.Departments.objects.filter(branch__id=branch_id).order_by('name_en')
                self.fields['shift_name'].queryset = working_shift_setup_models.WorkingShiftSetup.objects.filter(branch__id=branch_id).order_by('shift_name')
                # self.fields['leave_approver'].queryset =employee_models.Employees.objects.filter(branch__id=branch_id).order_by('name_en')
            except (ValueError, TypeError):
                pass  # invalid input from the client; ignore and fallback to empty City queryset
        
        elif self.instance.pk:
                self.fields['branch'].queryset = branch_models.Branches.objects.all()
        # self.fields['designation'].queryset = designation_models.Designations.objects.none()
        if  'department' in self.data:
            try:
                department_id=int(self.data.get('department'))
                self.fields['designation'].queryset = designation_models.Designations.objects.filter(department__id=department_id).order_by('name_en')
            except (ValueError, TypeError):
                pass  # invalid input from the client; ignore and fallback to empty City queryset
        elif self.instance.pk:
             self.fields['designation'].queryset = designation_models.Designations.objects.all()

