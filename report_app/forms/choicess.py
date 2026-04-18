import datetime

select_month = (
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


over_time=(
        ('--SELECT--','--SELECT--'),
        ('Eligible','Worker'),
        ('Ineligible','Staff'),
        
    )


year=datetime.datetime.now().year 
for i in range(year,year+1):
    CHOICES =(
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
year=datetime.datetime.now().year 
for i in range(year,year+2):
    YEAR_CHOICES =(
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

eid=(
    ('','--SELECT--'),
    ('eid-al-fitr','Eid al-Fitr'),
    ('eid-al-adha','Eid al-Adha'),
)

actual_salary_sheet_late_penalty = (
    ('with_late', 'With Late Penalty'),
    ('with_out_late', 'With Out Late Penalty')
)

for i in range(year,year+1):
    CHOICES_LEFTEE =(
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

employment_status =(
    ('','--SELECT--'),
    ('all',"All"),
    ('running','Running'),
    ('resign','Resign'),
    ('left','Leftee'),
    ('new employee','New Employee'),
    ('without_left','Without Leftee')
)

employee_status =(
    ('','--SELECT--'),
    ('all',"All"),
    ('running','Running'),
    ('resign','Resign'),
    # ('left','Leftee'),
    ('new employee','New Employee'),
    ('without_left','Without Leftee')
)
category=(
    ('','--SELECT--'),
    ('0_89','Category 1: 0 days - 89 days'),
    ('90_179','Category 2: 90 days - 179 days'),
    ('180_364','Category 3: 180 days -364 days'),
    ('365','Category 4: 365 days and above')
)

increment_type=(
        ('','--SELECT--'),
        ('regular','Regular'),
        ('staff','Staff'),
        ('special','Special'),
    )
inc_type=(
        ('','--SELECT--'),
        ('regular','Regular'),
        ('staff','Staff'),
      
    )