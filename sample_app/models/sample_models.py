from django.db import models
from merchant_app.models import style_models, merchant_team_models,supplier_models
from sample_app.models import sample_department_models, sample_size_quantity_models,sample_section_models
from registration_app.models import user_models
from hr_app.models import employee_models
import datetime
from django.db.models import Sum
from datetime import timedelta
from django.utils import timezone
sample_order_category = (
    ("", "--SELECT--"),
    ('Proto type', 'Proto type'),
    ('1st fit', '1st fit'),
    ('2nd fit', '2nd fit'),
    ('PP', 'PP'),
    ('Top', 'Top'),
    ('Sales Man Sample', 'Sales Man Sample'),
    ('Finishing Sample', 'Finishing Sample'),
    ('Shipping Sample', 'Shipping Sample'),
    ('Gold Seal Sample', 'Gold Seal Sample'),
    ('EOP Sample', 'EOP Sample')
)

buyer_status_category = (
    ("", "--SELECT--"),
    ('Approved', 'Approved'),
    ('Rejected', 'Rejected'),
    ('Pending', 'Pending')
)

merchant_end_sample_status = (
    ("", "--SELECT--"),
    ('not_submitted', 'Not Submitted'),
    ('submitted', 'Submitted'),
    ('cancel', 'Cancel'),
    
)

sample_end_sample_status = (
    ("", "--SELECT--"),
    ('acknowledged','Acknowledged'),
    ('pattern','In Pattern'),
    ('sewing','In Sewing'),
    ('wash','In Wash'),
    ('finishing', 'In Finishing'),
    ('completed', 'Completed'),
    ('cancel', 'Cancel'),
    # ('submitted', 'Submitted')
)
trim_card_rcv_status = (
    ("", "--SELECT--"),
    ('yes','YES'),
    ('no', 'NO')
)
reprogram_reason_choices =(
    ('rejection', 'For Buyer Rejection'),
    ('due_to_not_submission', 'Due To Not Submission'),
    ('staging', 'Staging'),
    ('change_in_buyer_requirements', 'Change In Buyer Requirements'),
)

combined_material_type_choices = (
    ('','--SELECT--'),
    ('fabric_package', 'Fabric Package'),
    ('accessory_package', 'Accessory Package'),
    ('wash_details', 'Wash Details'),
    ('print_details', 'Print Details'),
    ('embroidery_details', 'Embroidery Details'),

)

sample_action=(
    ('created','Created'),
    ('updated','Updated'),
    ('deleted','Deleted'),
)
test_sample=(
    ('under_production','Under Production'),
    ('rejected','Rejected'),
    ('acceptable','Acceptable'),
)
class SampleCategories(models.Model):
    category = models.CharField(max_length=150)
    text_color = models.CharField(max_length=50)
    background_color = models.CharField(max_length=50)
    costing_need = models.BooleanField(default=False)

    def __str__(self):
        return self.category

class Samples(models.Model):
    style = models.ForeignKey(style_models.Styles, on_delete = models.PROTECT, related_name = "samples_styles")
    sample_quantity = models.IntegerField(null=True, blank=True)
    req_submission_date = models.DateField()
    actual_submission_date = models.DateField()
    sample_end_actual_submission_date = models.DateField(null=True, blank=True)
    last_date_of_buyer_comment = models.DateField(null=True, blank=True)
    sample_status_merchant_end = models.CharField(choices = merchant_end_sample_status, max_length = 20, default='not_submitted')
    sample_status_sample_end = models.CharField(choices = sample_end_sample_status, max_length = 20, null=True, blank=True)
    sample_activity_start_date = models.DateField(null=True, blank=True)
    sample_activity_end_date = models.DateField(null=True, blank=True) #actual submission date
    sample_assigned_to = models.ForeignKey(sample_department_models.SampleRegisteredDepartments, on_delete = models.PROTECT, related_name = "samples_registered_department", null=True, blank=True)
    sample_category = models.ForeignKey(SampleCategories, related_name='sample_category', on_delete=models.PROTECT)
    smooth_production_remarks = models.TextField(null=True, blank=True)
    better_workmanship_remarks = models.TextField(null=True, blank=True)
    increasing_output_remarks = models.TextField(null=True, blank=True)
    iron_section_remarks = models.TextField(null=True, blank=True)
    finishing_section_remarks = models.TextField(null=True, blank=True)
    remarks = models.CharField(max_length = 250, null=True, blank=True)
    created_by = models.ForeignKey(user_models.Users, on_delete=models.CASCADE, related_name='sample_create_user')
    merchant_team = models.ForeignKey(merchant_team_models.MerchantTeams, on_delete=models.CASCADE, related_name='sample_merchant_team')
    planned_submission_date = models.DateField(null=True, blank=True)
    requisition_raise_date = models.DateField(default=datetime.date.today)
    product_recieved_by = models.ForeignKey(employee_models.Employees, related_name='sample_received_employee',on_delete=models.CASCADE, blank=True, null=True)
    trim_card_rcv = models.CharField(max_length=150,choices=trim_card_rcv_status,null=True, blank=True)
    reprogram_reason = models.CharField(max_length=150,choices=reprogram_reason_choices,null=True, blank=True)

    special_notes_merchant = models.TextField(blank = True, null=True)
    sample_section=models.ForeignKey(sample_section_models.SampleSections,related_name='sample_section_info',on_delete=models.PROTECT,blank=True,null=True)
    planned_pattern_date = models.DateField(blank = True, null=True)
    planned_sewing_date = models.DateField(blank = True, null=True)
    planned_wash_date = models.DateField(blank = True, null=True)
    planned_print_date = models.DateField(blank = True, null=True)
    planned_embroidery_date = models.DateField(blank = True, null=True)
    actual_pattern_date = models.DateField(blank = True, null=True)
    pattern_difficultie = models.TextField(blank = True, null=True)
    actual_sewing_date = models.DateField(blank = True, null=True)
    sewing_difficultie = models.TextField(blank = True, null=True)
    actual_wash_date = models.DateField(blank = True, null=True)
    wash_difficultie = models.TextField(blank = True, null=True)

    actual_print_date = models.DateField(blank = True, null=True)
    print_difficultie = models.TextField(blank = True, null=True)

    actual_embroidery_date = models.DateField(blank = True, null=True)
    embroidery_difficultie = models.TextField(blank = True, null=True)
    actual_cutting_date = models.DateField(blank = True, null=True)
    cutting_difficultie = models.TextField(blank = True, null=True)
    actual_finishing_date = models.DateField(blank = True, null=True)
    finishing_difficultie = models.TextField(blank = True, null=True)

    actual_packing_date = models.DateField(blank = True, null=True)
    packing_difficultie = models.TextField(blank = True, null=True)
    other_difficultie = models.TextField(blank = True, null=True,default=None)
    test_difficultie = models.TextField(blank = True, null=True)
    sample_deliver_employee=models.ForeignKey(sample_section_models.SampleEmployee,related_name='sample_deliver_employee',on_delete=models.PROTECT,blank = True, null=True)
    sample_submission_date = models.DateField(default=datetime.date.today,blank = True, null=True)
    extention_date = models.DateField(null=True, blank=True)
    courier_date = models.DateField(null=True, blank=True)
    courier_details = models.CharField(max_length = 250, null=True, blank=True)
    buyer_status = models.CharField(choices = buyer_status_category, max_length = 20, null=True, blank=True)
    sample_status = models.CharField(choices = buyer_status_category, max_length = 20, null=True, blank=True)
    buyer_comment = models.TextField(null=True, blank=True)
    buyer_approved_qty = models.IntegerField(default=0,null=True, blank=True)
    buyer_rejected_qty = models.IntegerField(default=0,null=True, blank=True)
    supportive_documents = models.FileField(blank=True, null=True, upload_to ='sample/BuyerComment/documents/')
    remarks=models.TextField(null=True, blank=True,max_length=250)
    test_sample=models.CharField(max_length=250,blank = True, null=True,choices=test_sample)
    delivery_to = models.TextField(blank = True, null=True)
    updated_at = models.DateTimeField(auto_now=True)
    def save(self, *args, **kwargs):
        self.merchant_team  = self.style.team
        super(Samples, self).save(*args, **kwargs)


    @property
    def total_ordered_qty(self):
        qty = sample_size_quantity_models.SampleSizes.objects.filter(sample=self).aggregate(Sum('quantity'))['quantity__sum'] or 0
        return qty
    
    @property
    def producation_issues(self):
        
        producation_issues=False
        if any(d for d in [
            self.pattern_difficultie, 
            self.sewing_difficultie, 
            self.wash_difficultie, 
            self.print_difficultie, 
            self.embroidery_difficultie, 
            self.cutting_difficultie, 
            self.finishing_difficultie, 
            self.packing_difficultie, 
            self.other_difficultie, 
            self.test_difficultie
        ] if d and d.strip()):
            producation_issues=True   
        return producation_issues
    def submission_variance_day(self):
        if self.planned_submission_date is not None:
            planned_submission_date=self.planned_submission_date
        else:
            planned_submission_date=self.sample_submission_date
        delta = self.sample_submission_date - planned_submission_date
        return delta.days
    
    def buyer_dcn_pending_qty(self):
        return self.total_ordered_qty-self.buyer_approved_qty-self.buyer_rejected_qty
    @property
    def sample_number(self):
        return str(self.style) + "/" + str(self.sample_category) + "/" + str(self.req_submission_date)+"/"+str(self.id)
class SampleCombinedMaterialDetails(models.Model):
    sample = models.ForeignKey(Samples, related_name='combined_material_sample', on_delete=models.CASCADE)
    material_type = models.CharField(max_length=150, choices=combined_material_type_choices)
    description = models.TextField(blank=True, null=True)
    edd = models.DateField(null=True, blank=True)
    related_document = models.FileField(blank=True, null=True, upload_to ='sampling/combined_materials/')
    supplier = models.ForeignKey(supplier_models.Suppliers, blank=True,null=True,related_name='combined_sample_supplier', on_delete=models.CASCADE)
    material_receive_date_sample=models.DateField(null=True, blank=True)
    remarks=models.CharField(null=True, blank=True,max_length=250,default='N/A')
    class Meta:
        unique_together = ('sample','material_type',)

    @property
    def status(self):
        temp=False
        material_rcv_status_check_date=timezone.now().date()  + timedelta(days=3)
        material_rcv_status_check_date2=timezone.now().date()  + timedelta(days=2)
        material_rcv_status_check_date3=timezone.now().date()  + timedelta(days=1)
        if self.material_receive_date_sample == None:
            temp=True
            return temp
        elif self.sample.planned_sewing_date:
            if self.sample.planned_sewing_date == material_rcv_status_check_date or self.sample.planned_sewing_date == material_rcv_status_check_date2  or self.sample.planned_sewing_date == material_rcv_status_check_date3:
                if self.material_receive_date_sample == None:
                    temp=True
                else:
                    temp=False
        print('self.material_receive_date_sample',self.material_receive_date_sample)
        return temp
# class SampleBuyerComment(models.Model):
#     sample=models.OneToOneField(Samples,on_delete=models.PROTECT,related_name='samplebuyercomment')
class SampleChangeLog(models.Model):
    model_name=models.CharField(max_length=225)
    object_id=models.IntegerField()
    field_name=models.CharField(max_length=225)
    old_value=models.TextField(blank=True,null=True)
    new_value=models.TextField(blank=True,null=True)
    changed_at=models.DateTimeField()
    changed_by=models.ForeignKey(user_models.Users, on_delete=models.CASCADE, related_name='sample_user_changed_by')
    action=models.CharField(choices=sample_action,max_length=250)