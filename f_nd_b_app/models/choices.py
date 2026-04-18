document_type=(
    ('','--SELECT--'),
    ('foreign','Foreign'),
    ('local','Local'),

)

type=(

    ('lc','LC'),
    ('sc','SC'),
    ('both_lc_sc','Both LC SC'),

)

item_type=(
    ('','--SELECT--'),
    ('fabric',"Fabric"),
    ('accessories',"Accessories"),
    ('wash',"Wash")
)


material_type_choices = (
    ('','--SELECT--'),
    ('fabrics', 'Fabrics'),
    ('accessories', 'Accessories'),
    ('wash', 'Wash'),
    ('embroidery', 'Embroidery'),
    ('print', 'Print'),
    ('material_test', 'Material Test'),
    ('cm', 'CM'),
    ('other', 'Other'),
    ('commercial', 'Commercial'),
    ('courier', 'Courier'),
    ('profit_margin', 'Profit Margin'),
    ('a_c_1', 'A C 1'),
    ('a_c_2', 'A C 2'),
    ('freight', 'Freight'),
    ('insurance', 'Insurance'),
    ('duty', 'Duty'),
)

price_mode_choices =(
    ('fob',"FOB"),
    ('cif',"CIF"),
    ('cnf',"CNF"),
)
user_role=(
    ('','--SELECT--'),
    ('team_admin','Team Admin'),
    ('regular_user','Regular User'),

)
payment_mode_choices=(
    ('', "--SELECT--"),
    ('tt', "TT Payment"),
    ('cash', "Cash Payment"),
)
budget_mode_of_order_choices = (
    ('', '--SELECT--'),
    ('cm', 'CM'),
    ('cmptw','CMPTW'),
    ('fob',"FOB")
)
type = (

    ('old_system', 'Old System'),
)
goods_type=(
    ('', '--SELECT--'),
    ('fabric','Fabric'),
    ('accessories', 'Accessories'),
    ('wash', 'Wash'),
    ('embroidery', 'Embroidery'),
    ('print', 'Print'),
    ('combined', 'Combined'),
)
costing_adjustment_type = (
    ('no', "NO"),
    ('yes', "YES"),
)
payment_type = (
    ('btb',"BTB"),
    ('cash', "Cash"),
)
