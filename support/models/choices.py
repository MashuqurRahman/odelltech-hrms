
gender =(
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
marital_status = (
        ('','--SELECT--'),
        ('married','Married'),
        ('unmarried','Unmarried')
    )
employment_status =(
        ('running','Running'),
        ('provision', 'Provision'),
        ('left','Left'),
        ('unpaid','Unpaid'),
        ('resign','Resign')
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
        ('','--SELECT--'),
        ('pending','Pending'),
        ('need_authority_approval','Need Authority Approval'),
        ('acknowledged','Acknowledged'),
        ('processing','Processing'),
        ('testing','Testing'),
        ('completed','Completed'),
        ('closed','Closed'),
    )

# support_type=(
#         ('','--SELECT--'),
#         ('bug','Bug'),
#         ('new_change','New Change'),
#         ('change_request','Change Request'),
#         ('support','Support'),
#     )
module_name =(
        ('','--SELECT--'),
        ('hr','HR'),
        ('merchnat','Merchant'),
        ('ie','IE'),
        ('sample','Sample'),
        ('accounts','Accounts'),
        ('commercial','Commercial'),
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
        ('ML','Matanity Levae'),
        ('OL','Other Levae'),
        ('UL','Unpaid Leave'),
)
leave_aplication_types=(
         ('','--SELECT--'),
        ('CL','Casual Leave'),
        ('SL','Sick Leave'),
        ('ML','Matanity Levae'),
        ('EL','Earn Leave'),
        ('OL','Other Levae'),
        ('UL','Unpaid Leave'),
)


leftee_process = (
        ('discrete','Discrete'),
        ('continuous', 'Continuous'),
)
support_type =(
        ('','--SELECT--'),
        ('bug','BUG'),
        ('new_request','New Request'),
        ('change_request','Change Request'),
        ('query','Query'),
)