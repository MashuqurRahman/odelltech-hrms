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
eid=(
    ('','--SELECT--'),
    ('eid-al-fitr','Eid al-Fitr'),
    ('eid-al-adha','Eid al-Adha'),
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

category=(
    ('','--SELECT--'),
    ('0_89','Category 1: 0 days - 89 days'),
    ('90_179','Category 2: 90 days - 179 days'),
    ('180_364','Category 3: 180 days -364 days'),
    ('365','Category 4: 365 days and above')
)
method=(
    ('','--SELECT--'),
    ('is_percent','Percentage'),
    ('Amount','Fiexd Amount'),
)
increment_type=(
        ('','--SELECT--'),
        ('regular','Regular'),
        ('staff','Staff'),
        
    )