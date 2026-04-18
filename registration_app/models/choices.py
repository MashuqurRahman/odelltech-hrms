user_admin=(
        ('Mother_Organization_admin',"Mother Organization Admin"),
        ('Sister_Organization_admin',"Sister Organization Admin"),
        ('Branch',"Branch Admin"),
        ('Regular',"Regular Admin"),
    )
ot_proces=(
        ('','--SELECT--'),
        ('wh_ot',"Working Hour + OT Hour"),
        ('ot',"OT Hour"),
    )
user_mode=(
    ('','--SELECT--'),
    ('buyer_mode','Buyer Mode'),
    ('regular_mode','Regular Mode')
)
support_user_mode=(
    ('','--SELECT--'),
    ('support_mode','support Mode'),
    ('regular_mode','Regular Mode')
)
marchant_user=(
    ('merchant_not_user', "Merchant Not User"),
    ('merchant_sister_admin', "Merchant Sister Admin"),
    ('merchant_mother_admin', "Merchant Mother Admin"),
    ('merchant_team_admin', "Merchant Team Admin"),
    ('merchant_team_regular_user', "Merchant Team Regular User")
)

sample_user_type =(
        ('','--SELECT--'),
        ('coordinator','Coordinator'),
        ('section_head','Section Head'),
        ('pattern_master','Pattern Master'),
        ('supervisor','Supervisor'),
        ('sewing_qc','Sewing QC'),
        ('washing_supplier','Washing Supplier'),
        ('final_qc','Final QC'),
        ('delivery_section','Delivery Section'),
        ('sample_not_user', "Sample Not User"),
    )



account_user=(
        ('account_not_user',"Account Not User"),
        ('account_sister_admin',"Account Sister Admin"),
        ('account_mother_admin',"Account Mother Admin"),
        ('account_admin',"Account Admin"),
        ('account_regular_user',"Account Regular User"),
    )


user_role=(
        ('','--SELECT--'),
        ('mother_admin'," Mother Admin"),
        ('sister_admin',"Sister Admin"),
        ('branch_admin',"Branch Admin"),
        ('regular_user',"Regular User"),
    )


finance_and_banking_user=(
        ('finance_and_banking_not_user',"Finance and Banking Not User"),
        ('finance_and_banking_sister_admin',"Finance and Banking Sister Admin"),
        ('finance_and_banking_mother_admin',"Finance and Banking Mother Admin"),
        ('finance_and_banking_admin',"Finance and Banking Admin"),
        ('finance_and_banking_regular_user',"Finance and Banking Regular User"),
    )

module=(
    ('','--SELECT--'),
    ('hr',"HR"),
    ('merchant',"Merchant"),
    ('account',"Account"),
    ('ie',"IE"),
    
)