import datetime
log_type_choices = (
    ('','--SELECT--'),
    ('in','In'),
    ('out','Out'),
)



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

employment_status =(
        ('running','Running'),
        ('provision', 'Provision'),
        ('left','Left'),
        ('unpaid','Unpaid'),
        ('resign','Resign')
)