import datetime
year=datetime.datetime.now().year 
for i in range(year,year+1):
    year_list =(
    ('', '--SELECT--'),
    (i, i),
    (i-1, i-1),
    (i-2, i-2),
    (i-3, i-3),
    (i-4, i-4),
    (i-5, i-5),
    (i-6, i-6),
    (i-7, i-9),
    (i-8, i-8),
    (i-9, i-9),
    (i-10, i-10)
    )
month = (
    ('', '--SELECT--'),
    ('1', 'January'),
    ('2', 'February'),
    ('3', 'March'),
    ('4', 'April'),
    ('5', 'May'),
    ('6', 'June'),
    ('7', 'July'),
    ('8', 'August'),
    ('9', 'September'),
    ('10', 'October'),
    ('11', 'November'),
    ('12', 'December'),
)

    
salary_month = (
    ('1', 'January'),
    ('2', 'February'),
    ('3', 'March'),
    ('4', 'April'),
    ('5', 'May'),
    ('6', 'June'),
    ('7', 'July'),
    ('8', 'August'),
    ('9', 'September'),
    ('10', 'October'),
    ('11', 'November'),
    ('12', 'December'),
)


benefit_name =(
        ('','--SELECT--'),
        ('basic','Basic'),
        ('house_rent','House Rent'),
        ('food','Food'),
        ('conveyance','Conveyance'),
        ('medical','Medical'),
        ('night_bonus','Night Bonus'),
        ('tiffin_bill','Tiffin Bill'),
        ('attendence_bouns','Attendence Bouns'),
        ('productions_bouns','Productions Bouns'),
        ('eid_bouns','Eid Bouns'),
    
    )


benefit_type=(
        ('','--SELECT--'),
        ('deductions',' Deductions'),
        ('earning','Earning'),
        
    )
increment_type=(
        ('','--SELECT--'),
        ('regular','Regular'),
        ('special','Special'),
        ('staff','Staff'),

        
    )
disbursement_method=(
     ('','--SELECT--'),
     ('bank','Bank'),
     ('cash','Cash'),
)
which_percent=(
    ('','--SELECT--'),
    ('basic','Basic'),
    ('gross','Gross'),
    ('gorss_without_benefit','Gorss Without Benefit')
)

which_amount=(
    ('basic','Basic'),
    ('gross','Gross'),
    ('gorss_without_benefit','Gorss Without Benefit')
)
on_which_penalty=(
    ('','--SELECT--'),
    ('basic','Basic'),
    ('gross','Gross'),
    ('gorss_without_benefit','Gorss Without Benefit')
)

deduction_process=(
    # ('day_wise', 'Day Wise'),
    ('','--SELECT--'),
    ('hour_wise', 'Hour Wise'),
)

attendance_bonous_mode = (
    ('', '--SELECT--'),
    ('Salary Wise', 'Salary Wise'),
    ('Designition Wise', 'Designition Wise'),
    ('Not Applicable', 'Not Applicable')
)

over_time=(
        ('','--SELECT--'),
        ('Eligible','Eligible'),
        ('Ineligible','Ineligible'),
)
att_bonous_mode=(
        ('','--SELECT--'),
    ('without_leave','With Out Leave'),
    ('with_leave','With Leave'),
)
disbursement_status_choices=(
    ('','--SELECT--'),
    ('first_phase', 'First Phase'),
    ('second_phase', 'Second Phase'),
    ('second_phase', 'Second Phase'),
    ('third_phase','Third Phase'),
    ('not_disbursed', 'Not Disbursed')
)
creation=(
    ('','--SELECT--'),
    ('automatic', 'Automatic'),
    ('manually_update', 'Manually Update'),
)