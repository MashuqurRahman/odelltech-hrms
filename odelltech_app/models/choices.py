import datetime

year = datetime.datetime.now().year

module_choices = (
    ('', "--SELECT--"),
    ('merchant', "Merchant"),
    ('finance', "Finance"),
    ('hr_payroll', "HR & Payroll"),
    ('commercial', "Commercial"),
    ('ie', "IE"),
    ('others', "Others")
)

task_choices = (
    ('open', "Open"),
    ('close', "Closed")
)

task_type_choices = (
    ('', "--SELECT--"),
    ('new', "New"),
    ('change', "Change"),
    ('bug', "Bug/Issues")
)

priority_choices = (
    ('', "--SELECT--"),
    ("low", "Low"),
    ("medium", "Medium"),
    ("high", "High")
)

up_down_choices = (
    ('', "--SELECT--"),
    ('up', "Up"),
    ('down', "Down"),
)
initial_task_status_choices =( 
    ('','--SELECT'), 
    ('added_for_dev','Added For Devlopment'),
    ('open','Open'),
    ('close','Close'),
    ('rejected','Rjected')

    )

select_month = (
    ('', "--SELECT--"),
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

select_year = [('', "--SELECT--")]
for y in range(year, year-11, -1):
    select_year.append((str(y), str(y)))

