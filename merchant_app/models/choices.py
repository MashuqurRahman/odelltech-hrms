
fabric_type = (
    ('', '--SELECT--'),
    ('Shell', 'Shell'),
    ('Pocketing', 'Pocketing'),
    ('Lining', 'Lining'),
)
type_fabric=(
    ('','--SELECT--'),
    ('Woven','Woven'),
    ('Knit','Knit'),
)
fabric_mill_type = (
    ('', '--SELECT--'),
    ('Nominated', 'Nominated'),
    ('Own Source', 'Own Source'),
    ('foc', 'FOC'),
)

fabric_mill_orgin = (
    ('', '--SELECT--'),
    ('Imported', 'Imported'),
    ('Local', 'Local'),
    ('EPZ', 'EPZ'),
)
supplier_type=(
    ('nominated','Nominated'),
    ('own_source(LC)','Own Source(LC)'),
    ('foc','FOC'),
    ('by_cash','*By Cash'),
)


supplier_origin = (
    ('', '--SELECT--'),
    ('Imported', 'Imported'),
    ('Local', 'Local'),
    ('EPZ', 'EPZ'),
)
accessory_supplier_type = (
    ('', '--SELECT--'),
    ('Nominated', 'Nominated'),
    ('Own Source', 'Own Source'),
    ('FOC', 'FOC'),
)
category_type = (
    ('General Type', 'General Type'),
    ('Thread Type', 'Thread Type'),

)

items_type = (
    ('trim', "Trim"),
    ('packaging', "Packaging")
)

materiral_type =(
('', '--SELECT--'),
('fabrics', 'Fabrics'),
('accessories', "Accessories"),
('wash','Wash') 
)

unit_categary=(
    ('', '--SELECT--'),
    ('general_accessory_unit','General Accessory Unit'),
    ('weight_measurement_unit','Weight Measurement Unit'),
    ('length_measurement_unit','Length Measurement Unit'),
    ('volume_measurement_unit','Volume Measurement Unit'),
    ('density_measurement_unit','Density Measurement Unit'),
    ('thread','Thread ')
)

terms_conditions_choices=(
('', '--SELECT--'),
('shipment_terms','Shipment Terms'),
('insurance_cover_by', 'Insurance Cover By'),
('port_of_departure','Port of Departure'),
('partial_shipment','Partial Shipment'),
('transshipment', 'Transshipment'),
('country_of_shipment','Country of Shipment'),
('coo','Country of Origin'),
('quantity_to_ship','Quantity to Ship'),
('payment_terms', 'Payment Terms'),
('presentation_period', "Presentation Period"),
('bill_of_landing_cause',"Bill of Landing Cause")
)
mode_of_price=(
    ('', '--SELECT--'),
    ('FOB','FOB'),
    ('CNF','CNF'),
    ('CIF','CIF'),
    ('Landed_Cost','Landed Cost'),

)
budget_mode_of_price_choices = (
    ('', '--SELECT--'),
    ('fob', 'FOB'),
    ('cif','CIF'),
    ('cnf','CNF'),
    ('landed_cost','Landed Cost'),

)
budget_mode_of_order_choices = (
    ('', '--SELECT--'),
    ('cm', 'CM'),
    ('cmptw','CMPTW'),
    ('fob',"FOB")
)
fabric_type = (
    ('', '--SELECT--'),
    ('Shell', 'Shell'),
    ('Pocketing', 'Pocketing'),
    ('Lining', 'Lining'),
)

washing_plant_type = (
    ('', '--SELECT--'),
    ('Nominated', 'Nominated'),
    ('Own Source', 'Own Source'),
    ('FOC', 'FOC'),
)

washing_plant_origin = (
    ('', '--SELECT--'),
    ('Local', 'Local'),
    ('EPZ', 'EPZ')
)


manager_approval_status_choices = (
    ('','--SELECT--'),
    ('submitted', 'Submitted'),
    ('Approved', 'Approved'),
    ('not_submitted', 'Not Submitted')
)
submission_status_choice = (
    ('not_submitted', "Not Submitted"),
    ('submitted', "Submitted"),
)


delivery_terms_choices = (
    ('', "--SELECT--"),
    ('fob', "FOB"),
    ('fca', "FCA"),
)
export_submission_status_choice = (
    ('', '--SELECT--'),
    ('not_submitted', "Not Submit"),
    ('submitted', "Submit"),
)

mode_of_shipment=(
    ('', '--SELECT--'),
    ('air','AIR'),
    ('sea','SEA'),
    ('by_road','Road'),
    ('sea_air','Sea/Air'),
    ('air_sea','Air/Sea'),
)

payment_terms_type = (
    ('export', "Export"),
    ('merchant', "Merchant")
)