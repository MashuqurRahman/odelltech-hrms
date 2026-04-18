
import datetime

gender =(
       ('','--SELECT--'),
        ('male',"Male"),
        ('female',"Female"),
        ('others',"Others"),
    )
blood =(
        ('','--SELECT--'),
        ('A+','A+'),
        ('A-','A-'),
        ('B+','B+'),
        ('B-','B-'),
        ('AB+','AB+'),
        ('AB-','AB-'),
        ('O+','O+'),
        ('O-','O-'),

    )
over_time=(
        ('','--SELECT--'),
        ('Eligible','Eligible'),
        ('Ineligible','Ineligible'),

)
grade=(
        ('','--SELECT--'),
        ('1','1'),
        ('2','2'),
        ('3','3'),
        ('4','4'),
        ('999','999'),

)
marital_status = (
        ('','--SELECT--'),
        ('married','Married'),
        ('unmarried','Unmarried')
    )
employment_status =(
        ('running','Running'),
        ('provision', 'Provision'),
        ('unpaid','Unpaid'),
)
attendance_salary_status = (
        ('','--SELECT--'),
        ('applicable','Applicable'),
        ('not_applicable','Not Applicable'),
)
employment_type =(
        ('resign','Resign'),
        ('rejoning','Rejoning'),
)
year =(
        ('2021','2021'),
        ('2022','2022'),
        ('2023','2023'),
        ('2024','2024'),
        ('2025','2025'),
        ('2026','2026'),
)
status=(
        ('Pending','Pending'),
        ('Approved','Approved'),
        ('Rejected','Rejected'),
        # ('Reject','Reject'),
    )

transport=(
        ('','--SELECT--'),
        ('Own Transport','Own Transport'),
        ('Office Transport','Office Transport'),
        
)
nationality=( 
        ('Bangladesh',"Bangladeshi"),
        ('Afghanistan',"Afghan"),
        ('Argentina',"Argentine"),
        ('Australia',"Australian"),
        ('Belgium',"Belgian"),
        ('Brazil',"Brazilian"),
        ('Cambodia',"Cambodian"),
        ('Canada',"Canadian"),
        ('China',"Chinese"),
        ('Denmark',"Danish"),
        ('England',"English"),
        ('Finland',"Finnish"),
        ('France',"French"),
        ('Germany',"German"),
        ('India',"Indian"),
        ('Italy',"Italian"),
        ('Japan',"Japanese"),
        ('Russia',"Russian"),
        ('Singapore',"Singaporean"),
        ('others',"Others"),
)

answer_status=(
        ('answered','Answered'),
        ('Not Ans','Not Answer'),
)
leave_types=(
         ('','--SELECT--'),
        ('CL','Casual Leave'),
        ('SL','Sick Leave'),
        ('ML','Maternity Leave'),
        ('OL','Other Levae'),
        ('UL','ULeave Without Pay'),
)
leave_aplication_types=(
         ('','--SELECT--'),
        ('CL','Casual Leave'),
        ('SL','Sick Leave'),
        ('ML','Maternity Leave'),
        ('EL','Earn Leave'),
        ('OL','Other Levae'),
        ('UL','Leave Without Pay'),
)


leftee_process = (
        ('discrete','Discrete'),
        ('continuous', 'Continuous'),
)
religion=(
        ('','--SELECT--'),
        ('Islam','Islam'),
        ('Hinduism','Hinduism'),
        ('Christianity','Christianity'),
        ('Buddhism','Buddhism'),
        ('other','other'),
)

roaster_duty=(
        ('','--SELECT--'),
        ('non_roasting','Non Roaster Duty'),
        ('roasting','Roaster Duty'),
)

ot_mode=(
        ('','--SELECT--'),
        ('based_on_salary','Based on Salary'),
        ('fixed','Fixed'),
)

hired_for_this_status=(
    ('','--SELECT--'),
    ('yes','YES'),
    ('no','NO')
)
punch_status=(
    ('','--SELECT--'),
    ('regular','Regular'),
    ('single_punch','Single Punch'),

)
salary_model=(
    ('','--SELECT--'),
    ('regular','Regular'),
    ('single_punch','Single Punch'),
    ('attendance_without','Attendance Without'),
    ('manual_salary','Manual Salary')
)

select_month = (
        ('','--SELECT--'),
        (1, 'January'),
        (2, 'February'),
        (3, 'March'),
        (4, 'April'),
        (5, 'May'),
        (6, 'June'),
        (7, 'July'),
        (8, 'August'),
        (9, 'September'),
        (10, 'October'),
        (11, 'November'),
        (12, 'December'),
)



select_year=datetime.datetime.now().year 
for i in range(select_year,select_year+1):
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


working_type=(
    ('', '--SELECT--'),
    ('sewing', 'Sewing'),
    ('finishing', 'Finishing'),
    ('cutting', 'Cutting'),
    ('mid_management', 'Mid Management'),
    ('factory_management', 'Factory Management'),
    ('higher_management', 'Higher Management'),
    
    ('other','Others'),
)
productivity=(
    ('', '--SELECT--'),
    ('productive','Productive'),
    ('non_productive','Non Productive'),
)
ot_type=(
    ('', '--SELECT--'),
    ('ot','OT'),
    ('non_ot','Non OT'),
    ('fixed_ot', 'Fixed OT'),
)
employee_type=(
    ('', '--SELECT--'),
    ('operator','Operator'),
    ('helper','Helper'),
    ('iron_man','Iron Man'),
    ('pilot_run','Pilot Run'),
    ('administrative','Administrative'),
    ('other','Others'),
)

TYPE_CHOICES = (
    ('showcause', 'Showcause'),
    ('appreciation', 'Appreciation'),
)