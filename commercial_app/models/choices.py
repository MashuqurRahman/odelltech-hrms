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
    ('not_submitted', "Not Submitted"),
    ('submitted', "Submitted"),
)

mode_of_shipment=(
    ('', '--SELECT--'),
    ('air','AIR'),
    ('sea','SEA'),
    ('by_road','Road'),
    ('sea_air','Sea/Air'),
    ('air_sea','Air/Sea'),
)
port_of_loading=(
    ('', '--SELECT--'),
    ('chattogram_port','Chattogram Port'),
    ('dhaka_air_port','Dhaka Air Port'),
    ('benapole_port','Benapole Port')
)