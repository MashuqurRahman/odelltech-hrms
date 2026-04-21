from django.db import models
from django.core.validators import RegexValidator
from . import department_models
from datetime import date
from . import choices
from . import designation_models, attendance_device_models,working_place_models
# from attendance_app.models import working_setup_models
from . import department_models,skills_models
from django.db.models import Max
from mother_organization_app.models import sister_organization_models,mother_organization_models,branch_models
# from django.contrib.auth import get_user_model
# Users = get_user_model()
from django_resized import ResizedImageField
import importlib
#utilities
Numeric = RegexValidator(r'^[0-9]*$', 'Only number is  allowed.')
def upload_empoyee_image_path(instance,filename):
    return "employee/{code}/{filename}".format(code=instance.auto_employee_code,filename=filename)

def upload_employee_document_path(instance, filename):
    return "employee/{code}/documents/{filename}".format(code=instance.employee.auto_employee_code, filename=filename)

class Employees(models.Model):
    name_en = models.CharField(max_length=250,default=None)
    name_bn = models.CharField(max_length=250,default=None,blank=True,null=True)
    father_name_en = models.CharField(max_length=250,default=None,blank=True,null=True)
    father_name_bn = models.CharField(max_length=250,default=None,blank=True,null=True)
    mother_name_en = models.CharField(max_length=250,default=None,blank=True,null=True)
    mother_name_bn = models.CharField(max_length=250,default=None,blank=True,null=True)
    spouse_name = models.CharField(max_length=250,default=None,blank=True,null=True)
    gender = models.CharField(max_length=150, choices=choices.gender,default=None,null=True)
    marital_status = models.CharField(max_length=150, choices=choices.marital_status,default=None,blank=True,null=True)
    blood_group = models.CharField(max_length=150, choices=choices.blood,default=None,null=True,blank=True)
    over_time = models.CharField(max_length=150, choices=choices.over_time,default=None,null=True)
    birth_date = models.DateField(default=None,blank=True,null=True)
    age = models.IntegerField(null=True,blank=True,default=None)
    nid = models.CharField(max_length=20, validators=[Numeric],default=None,unique=True,blank=True,null=True)
    birth_certificate = models.CharField(max_length=20, validators=[Numeric],default=None,unique=True,blank=True,null=True)
    nationality = models.CharField(max_length=150,choices=choices.nationality, default='Bangladeshi')
    mobile = models.CharField(validators=[Numeric], max_length=50,default=None,null=True,blank=True)
    email = models.EmailField(default=None,blank=True,null=True)
    present_area_name = models.CharField(max_length=250,default=None,blank=True,null=True)
    present_house_no = models.CharField(max_length=250,default=None,blank=True,null=True)
    present_road_no = models.CharField(max_length=250,default=None,blank=True,null=True)
    present_sector_no = models.CharField(max_length=250,default=None,blank=True,null=True)
    present_section_no = models.CharField(max_length=250,default=None,blank=True,null=True)
    present_division = models.ForeignKey(sister_organization_models.Divisions, on_delete=models.PROTECT, related_name='employee_present_division',default=None,blank=True,null=True)
    present_district = models.ForeignKey(sister_organization_models.Districts, on_delete=models.PROTECT, related_name='employee_present_districs',default=None,blank=True,null=True)
    present_thana = models.ForeignKey(sister_organization_models.Thanas, on_delete=models.CASCADE, related_name='employee_present_thana',default=None,blank=True,null=True)
    present_PostOffice = models.CharField(max_length=150,default=None,blank=True,null=True)
    permanent_area_name = models.CharField(max_length=250,default=None,blank=True,null=True)
    permanent_house_no = models.CharField(max_length=250,default=None,blank=True,null=True)
    permanent_road_no = models.CharField(max_length=250,default=None,blank=True,null=True)
    permanent_sector_no = models.CharField(max_length=250,default=None,blank=True,null=True)
    permanent_section_no = models.CharField(max_length=250,default=None,blank=True,null=True)
    permanent_division = models.ForeignKey(sister_organization_models.Divisions, on_delete=models.CASCADE, related_name='employee_permanent_division',default=None,blank=True,null=True)
    permanent_district = models.ForeignKey(sister_organization_models.Districts, on_delete=models.CASCADE, related_name='employee_permanent_districs',default=None,blank=True,null=True)
    permanent_thana = models.ForeignKey(sister_organization_models.Thanas, on_delete=models.CASCADE, related_name='employee_permanent_thana',default=None,blank=True,null=True)
    permanent_PostOffice = models.CharField(max_length=150,default=None,blank=True,null=True)
    department = models.ForeignKey(department_models.Departments, on_delete=models.CASCADE, related_name='employee_department',default=None)
    designation = models.ForeignKey(designation_models.Designations, on_delete=models.CASCADE, related_name='employee_designation',default=None)
    shift_name = models.ForeignKey('attendance_app.WorkingShiftSetup', on_delete=models.CASCADE, related_name='employee_shift_name')
    user = models.OneToOneField('registration_app.Users', on_delete=models.CASCADE,blank=True,default=None,null=True)
    employee_code = models.CharField(max_length=50,blank=True,default=None,null=True)
    auto_employee_code = models.CharField(max_length=50,blank=True,unique=True,default=None,null=True)
    leave_approver = models.ForeignKey("self", on_delete=models.CASCADE, related_name='employee_leave_approver',blank=True, default=None, null=True)
    emplyment_status = models.CharField(max_length=120, choices=choices.employment_status,default='running')
    joining_date = models.DateField(default=None)
    rejoining_date = models.DateField(default=None,blank=True,null=True)
    grade_18 = models.CharField(max_length=120,default=None,blank=True,null=True)
    grade = models.CharField(max_length=120,choices=choices.grade,default=None,blank=True,null=True)
    gross_salary_18 = models.FloatField(default=None,blank=True,null=True)
    gross_salary = models.FloatField(default=None)
    basic = models.FloatField(default=None,blank=True,null=True)
    emergency_contact_no = models.IntegerField(default=None,blank=True,null=True)
    emergency_contact_address = models.CharField(max_length=250,default=None,blank=True,null=True)
    bank_ac = models.CharField(max_length=250,default=None,null=True,blank=True)
    bank_name = models.CharField(max_length=250,default=None,null=True,blank=True)
    rocket_number = models.CharField(max_length=16, validators=[Numeric], default=None, null= True, blank= True)
    committed_operation = models.CharField(max_length=250,default=None,null=True,blank=True)
    comitted_production_per_hour = models.FloatField(max_length=250,default=None,blank=True,null=True)
    image = ResizedImageField(size=[100, 100],upload_to = upload_empoyee_image_path,default=None,blank=True,null=True)
    mother_organization = models.ForeignKey(mother_organization_models.MotherOrganizations, related_name='employee_mother_organization', on_delete=models.PROTECT)
    sister_organization = models.ForeignKey(sister_organization_models.SisterOrganizations, related_name='employee_sister', on_delete=models.PROTECT)
    branch= models.ForeignKey(branch_models.Branches, related_name='employee_branch', on_delete=models.PROTECT)
    auto_increment_code=models.IntegerField(default=1)
    work_place=models.CharField(max_length=120,default=None,blank=True,null=True)
    work_place_without_space=models.CharField(max_length=120,default=None,blank=True,null=True)
    working_place= models.ForeignKey(working_place_models.WorkingPlace, related_name='working_place_branch', on_delete=models.PROTECT,blank=True,null=True)
    # attendance_without_salary_status= models.CharField(max_length=150,choices=choices.attendance_salary_status, default='not_applicable',blank=True)
    tax = models.FloatField(default=0,blank=True,null=True)
    lunch_bill= models.CharField(max_length=150,choices=choices.attendance_salary_status, default='not_applicable',blank=True)
    remarks=models.TextField(blank=True,null=True)
    Religion=models.CharField(max_length=150,choices=choices.religion,blank=True,null=True)
    # punch_status=models.CharField(max_length=150,choices=choices.punch_status,blank=True,null=True,default=None)
    salary_mode=models.CharField(max_length=150,choices=choices.salary_model,blank=True,null=True,default='regular')
    # leftee_date = models.DateTimeField(blank=True,null=True)
    duty_mode=models.CharField(max_length=150,choices=choices.roaster_duty,default='non_roasting')
    ot_mode=models.CharField(max_length=150,choices=choices.ot_mode, default='based_on_salary')
    fixed_ot_rate=models.FloatField(default=0)
    class Meta:
        ordering = ['-id']
        unique_together = ('employee_code','branch')
    def save(self, *args, **kwargs):
        today = date.today()
        try:
            self.age=int(int((today-self.birth_date).days)/365.25)
        except:
            pass
        if Employees.objects.filter(id=self.id).exists():
            super(Employees, self).save(*args, **kwargs)
        # else:  
        #     employee = Employees.objects.all().aggregate(Max('auto_increment_code'))
        #     print(employee)
        #     # auto_code=employee.auto_increment_code
        #     # self.auto_employee_code=self.department.short_name+'-'+str(auto_code)
        #     # self.auto_increment_code=str(auto_code)+'1'
        #     # super(Employees, self).save(*args, **kwargs)
        else:  
            
            employee = Employees.objects.all().aggregate(Max('auto_increment_code'))
           
            if employee:
                auto_code=employee['auto_increment_code__max']
                
                if auto_code is None:
                    auto_code=0
                print(type(auto_code))

                employee_number=int(auto_code)+1
                self.auto_employee_code=self.department.short_name+'-'+str(employee_number)
                self.auto_increment_code=employee_number
            else:
                self.auto_employee_code=self.department.short_name +'-'+'1'
                self.auto_increment_code += 1
            
            super(Employees, self).save(*args, **kwargs)

    def __str__(self):
        if self.employee_code:
            return "Code : {} Name :{}".format(self.employee_code,self.name_en)
        else:
            return "Code : {} Name :{}".format(self.auto_employee_code,self.name_en)
        
    def last_inc_time(self):
        inc_object = importlib.import_module('payroll_app.models.increment_models').Increments.objects.filter(employee=self, status='approved').order_by('-created_date').first()
        if inc_object:
            return "{}/{}/{}".format(1,inc_object.month,inc_object.year)
        else:
            return "No Inc History"
            


class EmployeeEducations(models.Model):
    employee = models.ForeignKey(Employees, on_delete=models.CASCADE, related_name='eduacation_employee',blank=True,default=None)
    degree = models.CharField(max_length=150,blank=True,default=None,null=True)
    group_department = models.CharField(max_length=150,blank=True,default=None,null=True)
    passing_year=models.IntegerField(blank=True,default=None,null=True)
    grade_point = models.CharField(max_length=150,blank=True,default=None,null=True)

class EmployeeSkills(models.Model):
    employee = models.ForeignKey(Employees, on_delete=models.CASCADE, related_name='skills_employee',blank=True,default=None,null=True)

    skills=models.ForeignKey(skills_models.Skills,on_delete=models.CASCADE, related_name='skills',blank=True,default=None,null=True)
    process=models.ForeignKey(skills_models.SkillProcess,on_delete=models.CASCADE, related_name='skills_process',blank=True,null=True)
    efficiency=models.IntegerField(validators=[Numeric],blank=True,null=True)
    smv=models.FloatField(blank=True,null=True,default=0)
    comitted_production_per_hour = models.CharField(max_length=150,blank=True,default=None,null=True)
    hired_for_this = models.CharField(max_length=150,blank=True,choices=choices.hired_for_this_status,null=True)
    remarks= models.CharField(max_length=150,blank=True,default=None,null=True)

class EmployeeExperiences(models.Model):
    employee = models.ForeignKey(Employees,on_delete=models.CASCADE,related_name='employee_experience',blank=True,default=None)
    position = models.CharField(max_length=250,blank=True,default=None,null=True)
    organization = models.CharField(max_length=250,blank=True,default=None,null=True)
    employment_type = models.CharField(max_length=150,blank=True,default=None,null=True)
    responsibility = models.CharField(max_length=250,blank=True,default=None,null=True)
    joining_date = models.CharField(max_length=250,blank=True,default=None,null=True)
    release_date = models.CharField(max_length=250,blank=True,default=None,null=True)

class Allowance(models.Model):
    name = models.CharField(max_length=150)
    calculate = models.CharField(max_length = 150)

class EmployeeAllowance(models.Model):
    employee = models.ForeignKey(Employees, on_delete=models.CASCADE, related_name = 'allowance_employee', blank=True)
    allowance = models.ForeignKey(Allowance, on_delete=models.CASCADE, max_length=250)
    value = models.FloatField()


class BiometricIDs(models.Model):
    employee = models.ForeignKey(Employees, on_delete=models.CASCADE, related_name = 'biometric_employee', blank=True)
    device = models.ForeignKey(attendance_device_models.AttendanceDevices, on_delete=models.CASCADE, related_name = 'attendance_divice_boimetric_id',blank=True,null=True)
    biometric_id = models.CharField(max_length=120,blank=True,null=True)
    mother_organization = models.ForeignKey(mother_organization_models.MotherOrganizations, related_name='biomerric_id_mother_organization',on_delete=models.PROTECT)
    sister_organization = models.ForeignKey(sister_organization_models.SisterOrganizations, related_name='biomerric_id_sister_organization_branch', on_delete=models.PROTECT)
    branch = models.ForeignKey(branch_models.Branches, related_name='biomerric_id_department_branch', on_delete=models.PROTECT)

    class Meta:
        unique_together = ('device', 'biometric_id',)
        
    def __str__(self):
        return str(self.device) + str(self.biometric_id)
    
    

class EmployeeDocument(models.Model):
    employee = models.ForeignKey(Employees, on_delete=models.CASCADE, related_name='employee_documents')
    document_name = models.CharField(max_length=200, blank=True, null=True)
    document_file = models.FileField(upload_to=upload_employee_document_path)
    uploaded_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.employee} - {self.document_name or self.document_file.name}"


class LefteeSheet(models.Model):
    employee=models.OneToOneField(Employees, on_delete=models.PROTECT, related_name='leftee_sheets_employee',default=None,)
    department=models.ForeignKey(department_models.Departments,on_delete=models.PROTECT,related_name='leftee_sheet_departement',default=None)
    designation=models.ForeignKey(designation_models.Designations,on_delete=models.PROTECT,related_name='leftee_sheet_designation',default=None)
    mother_organization = models.ForeignKey(mother_organization_models.MotherOrganizations, related_name='leftee_sheets_mother_organization',on_delete=models.PROTECT)
    sister_organization = models.ForeignKey(sister_organization_models.SisterOrganizations, related_name='leftee_sheets_sister_organization', on_delete=models.PROTECT)
    branch = models.ForeignKey(branch_models.Branches, related_name='leftee_sheets_branch', on_delete=models.PROTECT)
    month = models.CharField(max_length=10)
    year = models.CharField(max_length=10)
    process = models.CharField(choices=choices.leftee_process, max_length=20)
    number_of_days = models.IntegerField()
    leftee_date = models.DateTimeField()
    application_date = models.DateField(default=None,blank=True,null=True)
    employee_type=models.CharField(max_length=120, choices=choices.employment_type,default='left')
    
    def __str__(self):
        return self.employee.name_en
    
    

