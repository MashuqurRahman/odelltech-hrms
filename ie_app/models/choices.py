user_admin = (
    ('','--SELECT--'),
    ('central_user',"Central User"),
    ('factory_admin',"Factory Admin"),
    ('line_admin',"Line Admin"),
)

qc_choices = (
    ('',"--SELECT--"),
    ('qc1',"QC1"),
    ('qc2',"QC2"),
    ('qc3',"QC3"),
    ('qc4',"QC4"),
    ('end_line_qc', "End Line QC")
)

qc_unit_choicess = [
    ('',"--SELECT--"),
    ('pcs',"PCS"),
    ('bundle',"Bundle")
]

hour_choicess = [
    ('', "--SELECT--"),
    ('8', '8-9'),
    ('9', '9-10'),
    ('10', '10-11'),
    ('11', '11-12'),
    ('12', '12-13'),
    ('13', '13-14'),
    ('14', '14-15'),
    ('15', '15-16'),
    ('16', '16-17'),
    ('17', '17-18'),
    ('18', '18-19'),
    ('19', '19-20'),
    ('20', '20-21'),
    ('21', '21-22'),
    ('22', '22-23'),
    ('23', '23-00'),
    ('24', '00-01'),
    ('1', '01-02'),
    ('2', '02-03'),
    ('3', '03-04'),
    ('4', '04-05'),
    ('5', '05-06'),
    ('6', '06-07'),
    ('7', '07-08'),
]

CATEGORY_CHOICES = [
    ('', '--SELECT--'),
    ('sewing', 'Sewing'),
    ('finishing', 'Finishing'),
    ('cutting', 'Cutting'),
]
working_type=(
    ('', '--SELECT--'),
    ('sewing', 'Sewing'),
    ('finishing', 'Finishing'),
    ('cutting', 'Cutting'),
    ('mid_management', 'Mid Management'),
    ('higher_management', 'Higher Management'),
)
productivity=(
    ('', '--SELECT--'),
    ('productive','Productive'),
    ('non_productive','Non Productive'),
)
ot_type=(
    ('', '--SELECT--'),
    ('ot','OT'),
    ('non_ot','Non OT')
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