from django.contrib.auth.decorators import login_required
from django.shortcuts import redirect, render
from f_nd_b_app.models import files_models
import datetime


@login_required
def export_forecasting_report(request):
    order_lists = files_models.BacklogBudgets.objects.all()
    order_wise_export_lists = []
    for order in order_lists:
        lot_details = order.lot_wise_shipment_details
        if lot_details:
            for item in lot_details:
                for lot in item['lot_numbers']:
                    temp ={
                        'order': order,
                        'lot':lot,
                        'quantity':lot.quantity,
                        'unit_price':item['unit_price'],
                        'style':item['style'],
                        'export_value': item['unit_price']*lot.quantity
                        
                    }
                    order_wise_export_lists.append(temp)

    order_wise_export_lists.sort(key=lambda x: x['lot'].shipment_date)

    

    context = {
        'order_wise_export_lists':order_wise_export_lists
    }

    return render(request,'f_nd_b_app/report/export_forecasting_report.html',context)

