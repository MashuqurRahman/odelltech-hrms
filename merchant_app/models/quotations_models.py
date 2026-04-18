from .registered_department_models import UserHistory
from . import lot_number_models,style_models,merchant_team_models,supplier_models,fabric_models,fabric_unit_models,registered_department_models,accessory_models,accessory_unit_models
from mother_organization_app.models import branch_models, sister_organization_models, mother_organization_models
from . import choices
from django.db import models
from mother_organization_app.models import mother_organization_models, sister_organization_models, branch_models
from django.db import models
from registration_app.models import user_models
from hr_app.models import employee_models
from .registered_department_models import UserHistory, MerchantDepartments
from merchant_app.models import merchant_team_models
from django.core.validators import MinValueValidator
from django.core.exceptions import ValidationError
from django.core.validators import RegexValidator
import re
from datetime import datetime


class Quotations(models.Model):
    quotation_number=models.CharField(max_length=150, null=True, blank=True)
    buyer= models.CharField(max_length=150)
    buyer_address = models.TextField()
    submission_date = models.DateField(  null=True)
    created_at = models.DateTimeField(auto_now_add=True, blank=True, null=True)
    payment_terms = models.CharField(max_length=150, blank=True, null=True, default=None)
    validity = models.DateField( blank=True, null=True)
    production_term = models.CharField(max_length=150, blank=True, null=True, default=None)
    mother_organization = models.ForeignKey(mother_organization_models.MotherOrganizations, related_name='quotation_mother_organization',blank=True, null=True, on_delete=models.PROTECT)
    sister_organization = models.ForeignKey(sister_organization_models.SisterOrganizations, related_name='quotation_sister_organization',blank=True, null=True, on_delete=models.PROTECT)
    branch = models.ForeignKey(branch_models.Branches, related_name='quotation_branch',blank=True, null=True, on_delete=models.PROTECT)
    team = models.ForeignKey(merchant_team_models.MerchantTeams, related_name='quotation_team', on_delete=models.PROTECT, blank=True, null=True)
    created_by = models.ForeignKey('registration_app.Users', on_delete=models.PROTECT, related_name='quotation_created_by', default=None, null=True)
    

    def __str__(self):
        return str(self.quotation_number)
    @property
    def quotation_number(self):
        style_list = QuotationStyles.objects.filter(quotation=self)
        style = ''
        for item in style_list:
            style=''+item.style_number

        return "O'DELL/Quotations/{}/{}/{}".format(style,self.id, self.team)
    


sample_recevied_status =(
    ('', '--SELECT--'),
    ('not_recevied','Not Recevied'),
    ('received','Recevied')
)

sample_approval_status = (
    ('on_progress', 'On Progress'),
    ('Pending', 'Pending'),
    ('Approved', 'Approved'),
    ('Rejected', 'Rejected'),
)

costings_approval_status = (
    ('on_progress', 'On Progress'),
    ('Pending', 'Pending'),
    ('Approved', 'Approved'),
    ('Rejected', 'Rejected'),
)

is_cost_submit_status = (
    ('', '--SELECT--'),
    ('Not Submit', 'Submit Again'),
    ('Approved', 'Approved'),
    ('Rejected', 'Rejected'),
)
fabric_type = (
    ('', '--SELECT--'),
    ('Shell', 'Shell'),
    ('Pocketing', 'Pocketing'),
    ('Lining', 'Lining'),
)

fabric_mill_type = (
    ('', '--SELECT--'),
    ('Nominated', 'Nominated'),
    ('Own Source', 'Own Source'),
    ('foc', 'FOC'),
)

fabric_mill_orgin = (
    ('', '--SELECT--'),
    ('Imported', 'Imported'),
    ('Local', 'Local'),
    ('EPZ', 'EPZ'),
)


def no_special_characters_validator(value):
    special_characters_pattern = re.compile(r'[!@#$%^&*(),.?":{}|<>]')
    if special_characters_pattern.search(value):
        raise ValidationError('Special Characters Are Not Allowed.')




    
class QuotationStyles(UserHistory):
    
    style = models.ForeignKey(style_models.Styles, related_name='quotation_style_number', on_delete=models.PROTECT)

    entry_provider_user = models.ForeignKey(user_models.Users, related_name='quotation_style_user', on_delete=models.PROTECT,)
    quotation=models.ForeignKey('Quotations',related_name='quotation', on_delete=models.PROTECT,)
    style_number = models.CharField(max_length=150)
    mode_of_price=models.CharField(max_length=150,choices=choices.mode_of_price)
    style_description = models.CharField(max_length=150)
    season = models.CharField(max_length=150,blank=True, null=True,validators=[no_special_characters_validator])
    brand = models.CharField(max_length=150, blank=True, null=True)
    buyer = models.CharField(max_length=150, blank=True, null=True)
    ex_factory = models.DateField(blank=True, null=True)
    inquiry_recevie_date = models.DateField(blank=True, null=True)
    buyer_target_price = models.FloatField(blank=True, null=True,validators = [MinValueValidator(0)])
    revised_date = models.DateField(blank=True, null=True)
    factory = models.ForeignKey('FinanceCompanies', related_name='quotation_financecompanies_factory', on_delete=models.PROTECT,blank=True, null=True)
    remarks = models.TextField(blank=True, null=True)
    agent = models.CharField(max_length=150, blank=True, null=True)
    consumption = models.FileField(blank=True, null=True, upload_to ='merchandising/consumption/')
    minimarker = models.FileField(blank=True, null=True, upload_to ='merchandising/minimarker/')
    techpack = models.FileField(blank=True, null=True, upload_to ='merchandising/techpack/')
    is_user_lock = models.BooleanField(default=False)
    original_sample_recevied_status = models.CharField(max_length=100,choices = sample_recevied_status, blank=True, null=True)
    sample_approval_status = models.CharField(choices = sample_approval_status, max_length=100, blank=True, null=True)
    sample_submit_status = models.BooleanField(blank=True, null=True)
    costing_submit_status = models.BooleanField(blank=True, null=True)
    costing_approval_status = models.CharField(choices= costings_approval_status, default='pending', max_length=100, blank=True, null=True)
    budget_approval_status = models.CharField(choices= costings_approval_status, default='on_progress', max_length=100, blank=True, null=True)
    costing_rejection_comment = models.TextField(blank=True, null=True)
    is_lock = models.BooleanField(blank=True, null=True)
    is_material_submit = models.BooleanField(default=False)
    is_cost_submit_status = models.CharField(default="not_submit", choices=  is_cost_submit_status, max_length=20)
    team = models.ForeignKey(merchant_team_models.MerchantTeams, related_name='quotation_style_team', on_delete=models.PROTECT, blank=True, null=True)
    employee = models.ForeignKey(employee_models.Employees, related_name='quotation_style_employee', on_delete=models.PROTECT, blank=True, null=True)
    mother_organization = models.ForeignKey(mother_organization_models.MotherOrganizations, related_name='quotation_style_mother_organization',blank=True, null=True, on_delete=models.PROTECT)
    sister_organization = models.ForeignKey(sister_organization_models.SisterOrganizations, related_name='quotation_style_sister_organization',blank=True, null=True, on_delete=models.PROTECT)
    branch = models.ForeignKey(branch_models.Branches, related_name='quotation_style_branch',blank=True, null=True, on_delete=models.PROTECT)
    department=models.ForeignKey(MerchantDepartments,related_name='quotation_style_department',blank=True, null=True,on_delete=models.PROTECT)
    year = models.IntegerField(default=None, validators=[MinValueValidator(0)])
    production_factory = models.CharField(max_length=100, blank=True, null=True)
    approx_quantity = models.IntegerField(default=None, validators = [MinValueValidator(0)], blank=True, null=True)
    moq=models.IntegerField(default=None, validators = [MinValueValidator(0)], blank=True, null=True)
    spec_sheet = models.FileField(blank=True, null=True, upload_to ='merchandising/spec_sheet/')
    folding_method = models.CharField(max_length=200, blank=True, null=True)
    quotation_adjustment_submit_status = models.CharField(default='on_progress', blank=True, choices=costings_approval_status, max_length = 150)
    quotation_approval_rejection_comment = models.CharField(default=None, max_length=150, blank=True, null=True)


    def __str__(self):
        return str(self.style_number)

    def save(self, *args, **kwargs):
        self.year=self.created_date.year
        super(QuotationStyles, self).save(*args, **kwargs)
    def clean(self):
        super().clean()
        if self.inquiry_recevie_date is not None and self.ex_factory is not None:
            if self.inquiry_recevie_date >= self.ex_factory:
                raise ValidationError({'ex_factory': 'Exfactory Date Must be Greater Than Inquiry Date'})
            




class QuotationFabrics(models.Model):
    # fabric_material = models.ForeignKey(fabric_models.FabricMaterials, related_name = 'quotation_fabric_material', on_delete=models.PROTECT, null=True)
    fabric_application = models.CharField(choices=fabric_type, max_length=50)
    style = models.ForeignKey('QuotationStyles', related_name='quotation_fabric_style', on_delete=models.PROTECT)
    fabric=models.ForeignKey(fabric_models.Fabrics,on_delete=models.PROTECT,related_name='quotation_materials_fabric')
    mill_name = models.ForeignKey(supplier_models.Suppliers,on_delete=models.PROTECT,related_name='quotation_supplier_fabric',blank=True, null=True)
    mill_type = models.CharField(choices = fabric_mill_type, max_length=150,  null=True)
    mill_origin = models.CharField(choices= fabric_mill_orgin, max_length=100, blank=True, null=True)
    cuttable_width = models.CharField(blank=True, null=True,max_length=150,)
    unit = models.ForeignKey(fabric_unit_models.FabricUnits, related_name='quotation_fabric_units', on_delete=models.PROTECT)
    consumption = models.FloatField(validators=[MinValueValidator(0)])
    wastage = models.FloatField(validators=[MinValueValidator(0)])
    created_by_employee = models.CharField(max_length=150, blank=True, null=True)
    create_by_user = models.ForeignKey(user_models.Users, on_delete=models.PROTECT, related_name='quotation_fabric_create_by_user', blank=True, null=True)
    updated_by_employee = models.CharField(max_length=150, blank=True, null=True)
    updated_by_user = models.ForeignKey(user_models.Users, on_delete=models.PROTECT, blank=True, null=True)
    mother_organization = models.ForeignKey(mother_organization_models.MotherOrganizations, related_name='quotation_fabric_mother_organization',blank=True, null=True, on_delete=models.PROTECT)
    sister_organization = models.ForeignKey(sister_organization_models.SisterOrganizations, related_name='quotation_fabric_sister_organization',blank=True, null=True, on_delete=models.PROTECT)
    branch = models.ForeignKey(branch_models.Branches, related_name='quotation_fabric_branch',blank=True, null=True, on_delete=models.PROTECT)
    department=models.ForeignKey(registered_department_models.MerchantDepartments,related_name='quotation_fabric_department',blank=True, null=True,on_delete=models.PROTECT)
    total_uses = models.FloatField(blank=True, null=True, validators=[MinValueValidator(0)])
    cost_per_unit = models.FloatField(validators=[MinValueValidator(0)], null=True)
    total_cost = models.FloatField(validators=[MinValueValidator(0)], blank=True, null=True)

    def save(self, *args, **kwargs):
        if self.mill_type == 'foc':
            if int(self.cost_per_unit) > 0:
                raise ValidationError({'cost_per_unit': 'For foc this value must be 0'})
        super(QuotationFabrics, self).save(*args, **kwargs)

    class Meta:
        unique_together = ('style','fabric','fabric_application')
    
    @property
    
    def total_uses(self):
        total=self.consumption + (self.consumption * self.wastage / 100)
        return total

    @property

    def total_cost(self):
        cost_total=float(self.total_uses) * float(self.cost_per_unit)
        return cost_total

    def __str__(self):
        return (f"Fabric: {self.fabric.fabric_name}")
    


class QuotationAccesories(models.Model):
    # accessory_material = models.ForeignKey(accessory_models.AccesoriesMaterials, related_name='quotation_accessory_material',on_delete=models.PROTECT,null=True)
    style = models.ForeignKey('QuotationStyles', related_name='Quotation_Accesories_style', on_delete=models.PROTECT)
    accesory=models.ForeignKey(accessory_models.Accesories,related_name='Quotation_Accesories',on_delete=models.PROTECT)
    supplier = models.ForeignKey(supplier_models.Suppliers,on_delete=models.PROTECT,related_name='Quotation_supplier',blank=True, null=True)
    supplier_type = models.CharField(max_length=50, choices= choices.accessory_supplier_type, null=True)
    supplier_origin = models.CharField(max_length=50, choices=choices.supplier_origin, blank=True, null=True)
    material_description = models.CharField(max_length=200, blank=True, null=True)
    unit = models.ForeignKey(accessory_unit_models.AccessoryUnits, related_name='Quotation_Materials_Units', on_delete=models.PROTECT)
    consumption = models.FloatField(validators=[MinValueValidator(0)])
    wastage = models.FloatField(validators=[MinValueValidator(0)])
    total_uses = models.FloatField(validators=[MinValueValidator(0)], blank=True, null=True)
    created_by_employee = models.CharField(max_length=150, blank=True, null=True)
    create_by_user = models.ForeignKey(user_models.Users, on_delete=models.PROTECT, related_name='Quotation_Accesories_create_by_user', blank=True, null=True)
    updated_by_employee = models.CharField(max_length=150, blank=True, null=True)
    updated_by_user = models.ForeignKey(user_models.Users, on_delete=models.PROTECT, blank=True, null=True)
    
    department=models.ForeignKey(registered_department_models.MerchantDepartments,related_name='Quotation_Accesories_department',blank=True, null=True,on_delete=models.PROTECT)
    mother_organization = models.ForeignKey(mother_organization_models.MotherOrganizations, related_name='Quotation_Accesories_mother_organization',blank=True, null=True,  on_delete=models.PROTECT)
    sister_organization = models.ForeignKey(sister_organization_models.SisterOrganizations, related_name='Quotation_Accesories_sister_organization', blank=True, null=True, on_delete=models.PROTECT)
    branch = models.ForeignKey(branch_models.Branches, related_name='Quotation_AccesoriesMaterials_branch', blank=True, null=True, on_delete=models.PROTECT)
    
    cost_per_unit = models.FloatField(validators=[MinValueValidator(0)], null=True)
    total_cost = models.FloatField(blank=True, null=True, validators=[MinValueValidator(0)])
    
    def save(self, *args, **kwargs):
        self.total_uses = self.consumption + (self.consumption * self.wastage / 100)
        if self.supplier_type == 'FOC':
            if int(self.cost_per_unit) > 0:
                raise ValidationError({'cost_per_unit': 'For foc this value must be 0'})
      
        super(QuotationAccesories, self).save(*args, **kwargs)







    @property

    def total_cost (self):
        cost_total=float(self.total_uses) * float(self.cost_per_unit)
        return cost_total

    def __str__(self):
        return str(self.accesory.name)
    

washing_plant_type = (
    ('', '--SELECT--'),
    ('Nominated', 'Nominated'),
    ('Own Source', 'Own Source')
)

washing_plant_origin = (
    ('', '--SELECT--'),
    ('Local', 'Local'),
    ('EPZ', 'EPZ')
)

class QuotationWashings(models.Model):
    style = models.OneToOneField('QuotationStyles', related_name='quotation_washing_style', on_delete=models.PROTECT)
    name = models.ForeignKey(supplier_models.Suppliers, related_name="quotation_wash_supplier", on_delete=models.PROTECT)
    plant_type = models.CharField(max_length=100, choices=washing_plant_type)
    plant_origin = models.CharField(max_length=150, choices=washing_plant_origin)
    process_details = models.TextField()
    created_by_employee = models.CharField(max_length=150, blank=True, null=True)
    create_by_user = models.ForeignKey(user_models.Users, on_delete=models.PROTECT, related_name='quotation_washing_create_by_user', blank=True, null=True)
    updated_by_employee = models.CharField(max_length=150, blank=True, null=True)
    updated_by_user = models.ForeignKey(user_models.Users, on_delete=models.PROTECT, blank=True, null=True)
    
    department=models.ForeignKey(registered_department_models.MerchantDepartments,related_name='quotation_washing_department',blank=True, null=True,on_delete=models.PROTECT)
    mother_organization = models.ForeignKey(mother_organization_models.MotherOrganizations, related_name='quotation_washing_mother_organization',blank=True, null=True, on_delete=models.PROTECT)
    sister_organization = models.ForeignKey(sister_organization_models.SisterOrganizations, related_name='quotation_washing_sister_organization',blank=True, null=True, on_delete=models.PROTECT)
    branch = models.ForeignKey(branch_models.Branches,blank=True, null=True, related_name='quotation_washing_branch', on_delete=models.PROTECT)
    #style = models.ForeignKey('Styles', related_name='quotation_washing_coust_style', on_delete=models.PROTECT)
    process_cost = models.FloatField(validators=[MinValueValidator(0)], blank=True, null=True)
    d_crinkle = models.FloatField(validators=[MinValueValidator(0)], blank=True, null=True)
    whisker = models.FloatField(validators=[MinValueValidator(0)], blank=True, null=True)
    destroy = models.FloatField(validators=[MinValueValidator(0)], blank=True, null=True)
    sand_blasting = models.FloatField(validators=[MinValueValidator(0)], blank=True, null=True)
    pp_spray = models.FloatField(validators=[MinValueValidator(0)], blank=True, null=True)
    tagging = models.FloatField(validators=[MinValueValidator(0)], blank=True, null=True)
    other = models.FloatField(validators=[MinValueValidator(0)], blank=True, null=True)
    over_dye = models.FloatField(validators=[MinValueValidator(0)], blank=True, null=True)
    total_cost = models.FloatField(validators=[MinValueValidator(0)], blank=True, null=True)
    

    
    @property
    def total_cost (self):
        cost_total=self.process_cost + self.d_crinkle + self.whisker + self.destroy + self.sand_blasting + self.pp_spray + self.tagging + self.other + self.over_dye
        return cost_total
    
    def save(self, *args, **kwargs):
        self.process_cost = 0 if self.process_cost == None else self.process_cost
        self.d_crinkle = 0 if self.d_crinkle == None else self.d_crinkle
        self.whisker = 0 if self.whisker == None else self.whisker
        self.destroy = 0 if self.destroy == None else self.destroy
        self.sand_blasting = 0 if self.sand_blasting == None else self.sand_blasting
        self.pp_spray = 0 if self.pp_spray == None else self.pp_spray
        self.tagging = 0 if self.tagging == None else self.tagging
        self.other = 0 if self.other == None else self.other
        self.over_dye = 0 if self.over_dye == None else self.over_dye
        super(QuotationWashings, self).save(*args, **kwargs)
    
    def __str__(self):
        return str(self.name)


class QuotationPrints(models.Model):
    style = models.OneToOneField('QuotationStyles', related_name='quotation_print_style', on_delete=models.PROTECT)
    name = models.CharField(max_length=100)
    process_details = models.TextField()
    created_by_employee = models.CharField(max_length=150, blank=True, null=True)
    create_by_user = models.ForeignKey(user_models.Users, on_delete=models.PROTECT, related_name='quotation_print_create_by_user', blank=True, null=True)
    updated_bye_employee = models.CharField(max_length=150, blank=True, null=True)
    updated_by_user = models.ForeignKey(user_models.Users, on_delete=models.PROTECT, blank=True, null=True)
    entry_provider_user = models.ForeignKey(user_models.Users, related_name='quotation_print_entry_provider_user', on_delete=models.PROTECT, blank=True, null=True)
    department=models.ForeignKey(registered_department_models.MerchantDepartments,related_name='quotation_print_department',blank=True, null=True,on_delete=models.PROTECT)
    mother_organization = models.ForeignKey(mother_organization_models.MotherOrganizations, related_name='quotation_print_mother_organization',blank=True, null=True, on_delete=models.PROTECT)
    sister_organization = models.ForeignKey(sister_organization_models.SisterOrganizations, related_name='quotation_print_sister_organization',blank=True, null=True, on_delete=models.PROTECT)
    branch = models.ForeignKey(branch_models.Branches,blank=True, null=True, related_name='quotation_print_branch', on_delete=models.PROTECT)
    print_cost = models.FloatField(validators=[MinValueValidator(0)], null=True)
   
    
    def save(self, *args, **kwargs):
        self.print_cost = 0 if self.print_cost == None else self.print_cost
        super(QuotationPrints, self).save(*args, **kwargs)

    def __str__(self):
        return str(self.name)

class QuotationCM(models.Model):
    style = models.OneToOneField('QuotationStyles', related_name='quotation_cm_style', on_delete=models.PROTECT)
    smv = models.FloatField(validators=[MinValueValidator(0)], blank=True, null=True)
    efficiency = models.FloatField(validators=[MinValueValidator(0)], blank=True, null=True)
    number_of_machine = models.FloatField(validators=[MinValueValidator(0)], blank=True, null=True)
    man_power = models.PositiveIntegerField(validators=[MinValueValidator(0)], blank=True, null=True)
    target_production_per_minute = models.FloatField(validators=[MinValueValidator(0)], blank=True, null=True)
    machine_cost_per_minute = models.FloatField(validators=[MinValueValidator(0)], blank=True, null=True)
    others = models.FloatField(blank=True, null=True)
    total_cost_per_gmts = models.FloatField(blank=True, null=True)

    created_by_employee = models.CharField(max_length=150, blank=True, null=True)
    create_by_user = models.ForeignKey(user_models.Users, on_delete=models.PROTECT, related_name='quotation_cost_cm_create_by_user', blank=True, null=True)
    updated_bye_employee = models.CharField(max_length=150, blank=True, null=True)
    updated_by_user = models.ForeignKey(user_models.Users, on_delete=models.PROTECT, blank=True, null=True)
    entry_provider_user = models.ForeignKey(user_models.Users, related_name='quotation_cost_cm_entry_provider_user', on_delete=models.PROTECT, blank=True, null=True)
    department=models.ForeignKey(registered_department_models.MerchantDepartments,related_name='quotation_cost_cm_department',blank=True, null=True,on_delete=models.PROTECT)
    mother_organization = models.ForeignKey(mother_organization_models.MotherOrganizations, related_name='quotation_cost_cm_mother_organization',blank=True, null=True, on_delete=models.PROTECT)
    sister_organization = models.ForeignKey(sister_organization_models.SisterOrganizations, related_name='quotation_cost_cm_sister_organization',blank=True, null=True, on_delete=models.PROTECT)
    branch = models.ForeignKey(branch_models.Branches, related_name='quotation_cost_cm_branch', blank=True, null=True,on_delete=models.PROTECT)

    def save(self, *args, **kwargs):
        
        if self.others:
            self.smv = 0 if self.smv == None else self.smv
            self.efficiency = 0 if self.efficiency == None else self.efficiency
            self.number_of_machine = 0 if self.number_of_machine == None else self.number_of_machine
            self.man_power = 0 if self.man_power == None else self.man_power
            self.target_production_per_minute = 0 if self.target_production_per_minute == None else self.target_production_per_minute
            self.machine_cost_per_minute = 0 if self.machine_cost_per_minute == None else self.machine_cost_per_minute
            self.total_cost_per_gmts = self.others
            super(QuotationCM, self).save(*args, **kwargs)
        
        else:
            
            try:
                self.machine_cost_per_minute = 0 if self.machine_cost_per_minute == None else self.machine_cost_per_minute
                self.number_of_machine = 0 if self.number_of_machine == None else self.number_of_machine
                self.total_cost_per_gmts = (self.machine_cost_per_minute * self.number_of_machine) / 1
                super(QuotationCM, self).save(*args, **kwargs)

            except ZeroDivisionError:
                self.total_cost_per_gmts = 0
                super(QuotationCM, self).save(*args, **kwargs)


class QuotationCommercialAndOther(models.Model):
    style = models.OneToOneField('QuotationStyles', related_name='quotation_commercial_and_other_costing_style', on_delete=models.PROTECT)
    agent_commision1 = models.FloatField(validators=[MinValueValidator(0)], blank=True, null=True)
    agent_commision1_is_percent = models.BooleanField(default=False)
    agent_commision2 = models.FloatField(validators=[MinValueValidator(0)], blank=True, null=True)
    agent_commision2_is_percent = models.BooleanField(default=False)
    commercial_cost = models.FloatField(validators=[MinValueValidator(0)], blank=True, null=True)
    commercial_cost_is_percent = models.BooleanField(default=False)
    profit_margin = models.FloatField(validators=[MinValueValidator(0)], blank=True, null=True)
    profit_margin_is_percent = models.BooleanField(default=False)
    freight = models.FloatField(validators=[MinValueValidator(0)], blank=True, null=True)
    insurance = models.FloatField(validators=[MinValueValidator(0)], blank=True, null=True)
    duty = models.FloatField(validators=[MinValueValidator(0)], blank=True, null=True)
    duty_is_percent = models.BooleanField(default=False)
    remarks = models.TextField(blank=True, null=True)
    others = models.FloatField(validators=[MinValueValidator(0)], blank=True, null=True)
    courier_cost=  models.FloatField(blank=True, null=True)
    created_by_employee = models.CharField(max_length=150, blank=True, null=True)
    create_by_user = models.ForeignKey(user_models.Users, on_delete=models.PROTECT, related_name='quotation_commercial_and_other_costing_create_by_user', blank=True, null=True)
    updated_bye_employee = models.CharField(max_length=150, blank=True, null=True)
    updated_by_user = models.ForeignKey(user_models.Users, on_delete=models.PROTECT, blank=True, null=True)
    entry_provider_user = models.ForeignKey(user_models.Users, related_name='quotation_commercial_and_other_costing_entry_provider_user', on_delete=models.PROTECT, blank=True, null=True)
    department=models.ForeignKey(registered_department_models.MerchantDepartments,related_name='quotation_cost_commercial_and_other_department',blank=True, null=True,on_delete=models.PROTECT)
    mother_organization = models.ForeignKey(mother_organization_models.MotherOrganizations, related_name='quotation_commercial_and_other_costing_mother_organization', blank=True, null=True,on_delete=models.PROTECT)
    sister_organization = models.ForeignKey(sister_organization_models.SisterOrganizations, related_name='quotation_commercial_and_other_costing_sister_organization',blank=True, null=True, on_delete=models.PROTECT)
    branch = models.ForeignKey(branch_models.Branches, related_name='quotation_commercial_and_other_costing_branch',blank=True, null=True, on_delete=models.PROTECT)

    def save(self, *args, **kwargs):
        self.agent_commision1 = 0 if self.agent_commision1 == None else self.agent_commision1
        self.agent_commision2 = 0 if self.agent_commision2 == None else self.agent_commision2
        self.commercial_cost = 0 if self.commercial_cost == None else self.commercial_cost
        self.profit_margin = 0 if self.profit_margin == None else self.profit_margin
        self.freight = 0 if self.freight == None else self.freight
        self.insurance = 0 if self.insurance == None else self.insurance
        self.duty = 0 if self.duty == None else self.duty
        self.others = 0 if self.others == None else self.others
        super(QuotationCommercialAndOther, self).save(*args, **kwargs)

class QuotationEmbroideries(models.Model):
    style = models.OneToOneField('QuotationStyles', related_name='quotation_embroidery_style', on_delete=models.PROTECT)
    name = models.CharField(max_length=100)
    process_details = models.TextField()
    created_by_employee = models.CharField(max_length=150, blank=True, null=True)
    create_by_user = models.ForeignKey(user_models.Users, on_delete=models.PROTECT, related_name='quotation_embroidery_create_by_user', blank=True, null=True)
    updated_bye_employee = models.CharField(max_length=150, blank=True, null=True)
    updated_by_user = models.ForeignKey(user_models.Users, on_delete=models.PROTECT, blank=True, null=True)
    entry_provider_user = models.ForeignKey(user_models.Users, related_name='quotation_embroidery_entry_provider_user', on_delete=models.PROTECT, blank=True, null=True)
    department=models.ForeignKey(registered_department_models.MerchantDepartments,related_name='quotation_embroidery_department',blank=True, null=True,on_delete=models.PROTECT)
    mother_organization = models.ForeignKey(mother_organization_models.MotherOrganizations, related_name='quotation_embroidery_mother_organization',blank=True, null=True, on_delete=models.PROTECT)
    sister_organization = models.ForeignKey(sister_organization_models.SisterOrganizations, related_name='quotation_embroidery_sister_organization',blank=True, null=True, on_delete=models.PROTECT)
    branch = models.ForeignKey(branch_models.Branches,blank=True, null=True, related_name='quotation_embroidery_branch', on_delete=models.PROTECT)
    embroidery_cost = models.FloatField(validators=[MinValueValidator(0)],  null=True)


    
    def save(self, *args, **kwargs):
        self.embroidery_cost = 0 if self.embroidery_cost == None else self.embroidery_cost
        super(QuotationEmbroideries, self).save(*args, **kwargs)

    def __str__(self):
        return str(self.name)
    
class QuotationMaterialTests(models.Model):
    style = models.OneToOneField('QuotationStyles', related_name='quotation_material_test_style', on_delete=models.PROTECT)
    fabric_test_description = models.TextField(blank=True, null=True)
    fabric_test_cost = models.FloatField(blank=True, null=True)
    trim_test_description = models.TextField(blank=True, null=True)
    trim_test_cost = models.FloatField(blank=True, null=True)
    thread_test_description = models.TextField(blank=True, null=True)
    thread_test_cost = models.FloatField(blank=True, null=True)
    wash_test_description = models.TextField(blank=True, null=True)
    wash_test_cost = models.FloatField(blank=True, null=True)
    embroidery_test_description = models.TextField(blank=True, null=True)
    embroidery_test_cost = models.FloatField(blank=True, null=True)
    print_test_description = models.TextField(blank=True, null=True)
    print_test_cost = models.FloatField(blank=True, null=True)
    total_cost_per_gmts = models.FloatField(blank=True, null=True)
    created_by_employee = models.CharField(max_length=150, blank=True, null=True)
    create_by_user = models.ForeignKey(user_models.Users, on_delete=models.PROTECT, related_name='material_test_cost_create_by_user', blank=True, null=True)
    updated_bye_employee = models.CharField(max_length=150, blank=True, null=True)
    updated_by_user = models.ForeignKey(user_models.Users, on_delete=models.PROTECT, blank=True, null=True)
    entry_provider_user = models.ForeignKey(user_models.Users, related_name='material_test_cost_entry_provider_user', on_delete=models.PROTECT, blank=True, null=True)
    department=models.ForeignKey(registered_department_models.MerchantDepartments,related_name='material_test_cost_department',blank=True, null=True,on_delete=models.PROTECT)
    mother_organization = models.ForeignKey(mother_organization_models.MotherOrganizations, related_name='material_test_cost_mother_organization',blank=True, null=True, on_delete=models.PROTECT)
    sister_organization = models.ForeignKey(sister_organization_models.SisterOrganizations, related_name='material_test_cost_sister_organization',blank=True, null=True, on_delete=models.PROTECT)
    branch = models.ForeignKey(branch_models.Branches, related_name='material_test_cost_branch', blank=True, null=True,on_delete=models.PROTECT)
    
    def save(self, *args, **kwargs):
        self.fabric_test_description = 'Not Applicable' if self.fabric_test_description == '' else self.fabric_test_description
        self.fabric_test_cost = 0 if self.fabric_test_cost == None else self.fabric_test_cost
        self.trim_test_description = 'Not Applicable' if self.trim_test_description == '' else self.trim_test_description
        self.trim_test_cost = 0 if self.trim_test_cost == None else self.trim_test_cost
        self.thread_test_description = 'Not Applicable' if self.thread_test_description == '' else self.thread_test_description
        self.thread_test_cost = 0 if self.thread_test_cost == None else self.thread_test_cost
        self.wash_test_description = 'Not Applicable' if self.wash_test_description == '' else self.wash_test_description
        self.wash_test_cost = 0 if self.wash_test_cost == None else self.wash_test_cost
        self.embroidery_test_description = 'Not Applicable' if self.embroidery_test_description == '' else self.embroidery_test_description
        self.embroidery_test_cost = 0 if self.embroidery_test_cost == None else self.embroidery_test_cost
        self.print_test_description = 'Not Applicable' if self.print_test_description == '' else self.print_test_description
        self.print_test_cost = 0 if self.print_test_cost == None else self.print_test_cost
        self.total_cost_per_gmts = self.fabric_test_cost + self.trim_test_cost + self.thread_test_cost + self.wash_test_cost + self.embroidery_test_cost + self.print_test_cost
        super(QuotationMaterialTests, self).save(*args, **kwargs)

    @property
    def total_test_cost(self):
        return self.fabric_test_cost + self.trim_test_cost + self.thread_test_cost + self.wash_test_cost + self.embroidery_test_cost + self.print_test_cost