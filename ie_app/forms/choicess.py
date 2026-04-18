import datetime

select_month = (
    ('', '--SELECT--'),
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
    ('', '--SELECT--'),
    (i-5, i-5),
    (i-4, i-4),
    (i-3, i-3),
    (i-2, i-2),
    (i-1, i-1),
    (i, i),
    (i+1, i+1),
    (i+2, i+2),
    (i+3, i+3),
    (i+4, i+5),
    (i+5, i+5),
    )
type=(
    ('', '--SELECT--'),
    ('barcode','Barcode'),
    ('qrcode ','QR Code')
)