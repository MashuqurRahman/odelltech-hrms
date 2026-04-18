import datetime

year=datetime.datetime.now().year 
for i in range(year,year+1):

    CHOICES =(
    (i, i),
    (i+1, i+1),
    (i+2, i+2),
    (i+3, i+3),
    (i+4, i+4),
    (i+5, i+5),
    (i+6, i+6),
    (i+7, i+7),
    (i+8, i+8),
    (i+9, i+9),
    (i+10, i+10),
    )
    
employment_type =(
    ('','--SELECT--'),
    ('resign','Resign'),
    ('running','Running'),
    ('left','Leftee'),
    ('inactiavte','Inactivate')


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

select_appointment_letter = (
    ('','--SELECT--'),
    ('Letter_of_Commitment', 'অঙ্গীকার_পত্র'),
    ('Certificate_of_age_and_ability', 'বয়স ও সক্ষমতার প্রত্যয়নপত্র'),
    ('Application_for_the_job', 'চাকুরির জন্য আবেদন'),
    ('Appointment_letter', 'নিয়োগ পত্র'),
    ('Back_report_and_job_check_report', 'পশ্চাৎ প্রতিবেদন ও চাকুরী যাচাই রিপোর্ট'),
    ('Nominee_form', 'নমিনি ফরম'),
    ('Consent_to_work_night_shifts', 'রাত্রিকালীন কাজ করিবার সম্মতিপত্র'),
)

employment_status =(
        ('running','Running'),
        ('provision', 'Provision'),
        ('left','Left'),
        ('unpaid','Unpaid'),
        ('resign','Resign')
)