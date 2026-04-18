from secrets import choice
from django.db import models
from mother_organization_app.models import branch_models, sister_organization_models, mother_organization_models
from hr_app.models import employee_models,department_models,designation_models,working_place_models
from registration_app.models import user_models
from . import choices
from . import el_payment_models,advance_salary_models,personal_loan_models
from django.core.validators import MinValueValidator
from django.db.models import Q
import calendar
from datetime import date

class ValidSalarySheetManager(models.Manager):
    def get_queryset(self):
        qs = super().get_queryset().select_related("employee")
        valid_ids = []

        for sheet in qs:
            try:
                month = int(sheet.month)  # assumes month is numeric ("1".."12")
                last_day = calendar.monthrange(sheet.year, month)[1]
                last_date = date(sheet.year, month, last_day)

                if sheet.employee.joining_date <= last_date:
                    valid_ids.append(sheet.id)
            except Exception:
                continue

        return qs.filter(id__in=valid_ids)


class SalarySheets(models.Model):
    employee=models.ForeignKey(employee_models.Employees, on_delete=models.PROTECT, related_name='salary_sheets_employee',default=None)
    department=models.ForeignKey(department_models.Departments,on_delete=models.PROTECT,related_name='salary_sheet_departement',default=None)
    designation=models.ForeignKey(designation_models.Designations,on_delete=models.PROTECT,related_name='salary_sheet_designation',default=None)
    mother_organization = models.ForeignKey(mother_organization_models.MotherOrganizations, related_name='salary_sheets_mother_organization',on_delete=models.PROTECT)
    sister_organization = models.ForeignKey(sister_organization_models.SisterOrganizations, related_name='salary_sheets_sister_organization', on_delete=models.PROTECT)
    branch = models.ForeignKey(branch_models.Branches, related_name='salary_sheets_branch', on_delete=models.PROTECT)
    total_working_day=models.IntegerField(default=None)
    total_present_day=models.IntegerField(default=None)
    weekly_holiday=models.IntegerField(default=None)
    general_holiday=models.IntegerField(default=None)
    cl=models.IntegerField(default=0, null=True)
    ml=models.IntegerField(default=0, null=True)
    ol=models.IntegerField(default=0, null=True)
    el=models.IntegerField(default=0, null=True)
    sl=models.IntegerField(default=0, null=True)
    ul=models.IntegerField(default=0, null=True)
    basic=models.IntegerField(default=None)
    house_rent=models.IntegerField(default=None)
    food=models.IntegerField(default=None)
    conveyance=models.IntegerField(default=None)
    medical=models.IntegerField(default=None)
    gross_salary=models.IntegerField(default=None)
    absent_day=models.FloatField(default=None)
    late_time = models.FloatField(default=0.0)
    over_time_hours=models.FloatField(default=None)
    over_time_rate=models.FloatField(default=None)
    over_time_payable_taka = models.IntegerField(default=0)
    year=models.IntegerField(choices=choices.year_list,default=None)
    month=models.CharField(max_length=150,choices=choices.salary_month,default=None)
    mercy_time=models.IntegerField(default=0)
    mercy_days = models.IntegerField(default=0)
    stamp=models.IntegerField(default=0)
    on_which_penalty_permanent=models.CharField(max_length=150,choices=choices.on_which_penalty,default=None)
    on_which_penalty_provision=models.CharField(max_length=150,choices=choices.on_which_penalty,default=None)
    deduction_process = models.CharField(choices=choices.deduction_process, max_length=150)
    late_penalty_amount=models.IntegerField(default=0)
    before_penalty_amount = models.IntegerField(default=0)
    absent_penalty_amount = models.IntegerField(default=0)
    ml_amount = models.IntegerField(default=0)
    half_days = models.IntegerField(default=0)
    half_hours = models.IntegerField(default=0)
    employee_type = models.CharField(max_length=30)
    holidays_absent = models.IntegerField(default=0)
    attendance_bonus_amount = models.IntegerField(default=0)
    attendance_bonus_process = models.CharField(max_length=30, default='amount')
    late_count = models.BooleanField(default=False)
    work_place = models.CharField(max_length=100, null=True)
    tax = models.FloatField(default=0)
    lunch_bill = models.FloatField(default=0)
    night_bill = models.FloatField(default=0)
    tiffin_bill = models.FloatField(default=0)
    salary_submitted=models.BooleanField(default=False)
    punch_status=models.CharField(max_length=30,blank=True,null=True,default='regular')
    working_place= models.ForeignKey(working_place_models.WorkingPlace, related_name='salary_working_place_branch', on_delete=models.PROTECT,blank=True,null=True)
    disbursement_status = models.CharField(max_length=150, choices=choices.disbursement_status_choices,default='not_disbursed')
    creation=models.CharField(max_length=150,choices=choices.creation,default='automatic')
    extra_night_bill = models.FloatField(default=0)
    extra_tiffin_bill = models.FloatField(default=0)
    extra_over_time_hours=models.FloatField(default=0)
    extra_over_time_payable_taka = models.IntegerField(default=0)
    extra_payment_status=models.BooleanField(default=False)
    arrear_amount = models.FloatField(default=0,validators=[MinValueValidator(0)])
    # total_over_time_hours=models.FloatField(default=0)
    # objects = ValidSalarySheetManager()   # default: filtered
    # all_objects = models.Manager() 
    class Meta:
        ordering = ['-id']

    def __str__(self):
        return str(self.employee)
    def save(self, *args, **kwargs):
        try:
            self.working_place=self.employee.working_place
        except:
            pass
        super(SalarySheets, self).save(*args, **kwargs)
    @property
    def time_base_pay(self):
        if self.late_count== True:
            total=self.late_penalty_amount+self.before_penalty_amount
        else:
            total=0
    @property
    def total_over_time_hours(self):
        return self.extra_over_time_hours+self.over_time_hours


    @property
    def payable_taka(self):
        #el
        try:
           el_amount = el_payment_models.ELPayment.objects.get(month=self.month,year=self.year,salary_mode=True, employee=self.employee).payable_amount
        except:
            el_amount = 0
        
        advance_salary=0
        try:
            temp=advance_salary_models.AdvanceSalary.objects.get(employee__id=self.employee.id,month=self.month,year=self.year)
            advance_salary=temp.amount
        except:
            pass

        loan=0
        try:
            temp_loan=personal_loan_models.PersonalLoanInstallment.objects.get(employee__employee__id=self.employee.id,month=self.month,year=self.year)
            loan=temp_loan.amount
        except:
            pass
        if self.late_count:
            late= self.late_penalty_amount+self.before_penalty_amount
        else:
            late=0
        earnings = self.gross_salary+self.over_time_payable_taka+self.attendance_bonus_amount+self.night_bill+self.tiffin_bill+el_amount+self.arrear_amount

        deductions=self.stamp+late+self.absent_penalty_amount+self.tax+self.lunch_bill+advance_salary+loan+self.ml_amount

        total_payable_taka = earnings-deductions
        # if self.employee.employee_code=='200454':
        #     # print(self.gross_salary+self.over_time_payable_taka+self.attendance_bonus_amount+self.night_bill+self.tiffin_bill+el_amount)
        #     print(self.stamp, late, self.absent_penalty_amount, self.tax+self.lunch_bill ,advance_salary ,loan)
        return{
            "total_payable_taka":total_payable_taka,
            "paybale_without_lunch":total_payable_taka-self.lunch_bill,           
            'earnings': earnings,
            'deductions':deductions,
            'payble_without_late': total_payable_taka-late,
            'payble_with_absent_penalty_att_bonus':self.gross_salary+self.attendance_bonus_amount-self.absent_penalty_amount

        }




class PartialSalarySheets(models.Model):
    employee=models.ForeignKey(employee_models.Employees, on_delete=models.PROTECT, related_name='partial_salary_sheets_employee',default=None)
    department=models.ForeignKey(department_models.Departments,on_delete=models.PROTECT,related_name='partial_salary_sheet_departement',default=None)
    designation=models.ForeignKey(designation_models.Designations,on_delete=models.PROTECT,related_name='partial_salary_sheet_designation',default=None)
    mother_organization = models.ForeignKey(mother_organization_models.MotherOrganizations, related_name='partial_salary_sheets_mother_organization',on_delete=models.PROTECT)
    sister_organization = models.ForeignKey(sister_organization_models.SisterOrganizations, related_name='partial_salary_sheets_sister_organization', on_delete=models.PROTECT)
    branch = models.ForeignKey(branch_models.Branches, related_name='partial_salary_sheets_branch', on_delete=models.PROTECT)
    total_working_day=models.IntegerField(default=None)
    total_present_day=models.IntegerField(default=None)
    weekly_holiday=models.IntegerField(default=None)
    general_holiday=models.IntegerField(default=None)
    cl=models.IntegerField(default=0, null=True)
    ml=models.IntegerField(default=0, null=True)
    ol=models.IntegerField(default=0, null=True)
    el=models.IntegerField(default=0, null=True)
    sl=models.IntegerField(default=0, null=True)
    ul=models.IntegerField(default=0, null=True)
    basic=models.IntegerField(default=None)
    house_rent=models.IntegerField(default=None)
    food=models.IntegerField(default=None)
    conveyance=models.IntegerField(default=None)
    medical=models.IntegerField(default=None)
    gross_salary=models.IntegerField(default=None)
    absent_day=models.FloatField(default=None)
    late_time = models.FloatField(default=0.0)
    over_time_hours=models.FloatField(default=None)
    over_time_rate=models.FloatField(default=None)
    over_time_payable_taka = models.IntegerField(default=0)
    year=models.IntegerField(choices=choices.year_list,default=None)
    month=models.CharField(max_length=150,choices=choices.salary_month,default=None)
    mercy_time=models.IntegerField(default=0)
    mercy_days = models.IntegerField(default=0)
    stamp=models.IntegerField(default=0)
    on_which_penalty_permanent=models.CharField(max_length=150,choices=choices.on_which_penalty,default=None)
    on_which_penalty_provision=models.CharField(max_length=150,choices=choices.on_which_penalty,default=None)
    deduction_process = models.CharField(choices=choices.deduction_process, max_length=150)
    late_penalty_amount=models.IntegerField(default=0)
    before_penalty_amount = models.IntegerField(default=0)
    absent_penalty_amount = models.IntegerField(default=0)
    half_days = models.IntegerField(default=0)
    half_hours = models.IntegerField(default=0)
    employee_type = models.CharField(max_length=30)
    holidays_absent = models.IntegerField(default=0)
    attendance_bonus_amount = models.IntegerField(default=0)
    attendance_bonus_process = models.CharField(max_length=30, default='amount')
    late_count = models.BooleanField(default=False)
    work_place = models.CharField(max_length=100, null=True)
    disbursement_status = models.CharField(max_length=150, choices=choices.disbursement_status_choices,default='not_disbursed')


    class Meta:
        ordering = ['-id']

    def __str__(self):
        return str(self.employee)
    
class DeleteSalarySheets(models.Model):
    employee=models.ForeignKey(employee_models.Employees, on_delete=models.PROTECT, related_name='delete_salary_sheets_employee',default=None)
    department=models.ForeignKey(department_models.Departments,on_delete=models.PROTECT,related_name='delete_salary_sheet_departement',default=None)
    designation=models.ForeignKey(designation_models.Designations,on_delete=models.PROTECT,related_name='delete_salary_sheet_designation',default=None)
    mother_organization = models.ForeignKey(mother_organization_models.MotherOrganizations, related_name='delete_salary_sheets_mother_organization',on_delete=models.PROTECT)
    sister_organization = models.ForeignKey(sister_organization_models.SisterOrganizations, related_name='delete_salary_sheets_sister_organization', on_delete=models.PROTECT)
    branch = models.ForeignKey(branch_models.Branches, related_name='delete_salary_sheets_branch', on_delete=models.PROTECT)
    total_working_day=models.IntegerField(default=None)
    total_present_day=models.IntegerField(default=None)
    weekly_holiday=models.IntegerField(default=None)
    general_holiday=models.IntegerField(default=None)
    cl=models.IntegerField(default=0, null=True)
    ml=models.IntegerField(default=0, null=True)
    ol=models.IntegerField(default=0, null=True)
    el=models.IntegerField(default=0, null=True)
    sl=models.IntegerField(default=0, null=True)
    ul=models.IntegerField(default=0, null=True)
    basic=models.IntegerField(default=None)
    house_rent=models.IntegerField(default=None)
    food=models.IntegerField(default=None)
    conveyance=models.IntegerField(default=None)
    medical=models.IntegerField(default=None)
    gross_salary=models.IntegerField(default=None)
    absent_day=models.FloatField(default=None)
    late_time = models.FloatField(default=0.0)
    over_time_hours=models.FloatField(default=None)
    over_time_rate=models.FloatField(default=None)
    over_time_payable_taka = models.IntegerField(default=0)
    year=models.IntegerField(choices=choices.year_list,default=None)
    month=models.CharField(max_length=150,choices=choices.salary_month,default=None)
    mercy_time=models.IntegerField(default=0)
    mercy_days = models.IntegerField(default=0)
    stamp=models.IntegerField(default=0)
    on_which_penalty_permanent=models.CharField(max_length=150,choices=choices.on_which_penalty,default=None)
    on_which_penalty_provision=models.CharField(max_length=150,choices=choices.on_which_penalty,default=None)
    deduction_process = models.CharField(choices=choices.deduction_process, max_length=150)
    late_penalty_amount=models.IntegerField(default=0)
    before_penalty_amount = models.IntegerField(default=0)
    absent_penalty_amount = models.IntegerField(default=0)
    half_days = models.IntegerField(default=0)
    half_hours = models.IntegerField(default=0)
    employee_type = models.CharField(max_length=30)
    holidays_absent = models.IntegerField(default=0)
    attendance_bonus_amount = models.IntegerField(default=0)
    attendance_bonus_process = models.CharField(max_length=30, default='amount')
    late_count = models.BooleanField(default=False)
    work_place = models.CharField(max_length=100, null=True)
    tax = models.FloatField(default=0,blank=True,null=True)
    lunch_bill = models.FloatField(default=0,blank=True,null=True)
    salary_submitted=models.BooleanField(default=False)
    punch_status=models.CharField(max_length=30,blank=True,null=True,default='regular')
    disbursement_status = models.CharField(max_length=150, choices=choices.disbursement_status_choices,default='not_disbursed')
    creation=models.CharField(max_length=150,choices=choices.creation,default='automatic')
    updated_user = models.ForeignKey(user_models.Users, related_name='salary_user', on_delete=models.PROTECT,blank=True,null=True,)
    class Meta:
        ordering = ['-id']

    def __str__(self):
        return str(self.employee)