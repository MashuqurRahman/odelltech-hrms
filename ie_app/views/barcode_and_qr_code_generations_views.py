# from django.shortcuts import render, redirect
# from django.contrib import messages
# from django.contrib.auth.decorators import login_required

# from ..forms import barcode_and_qr_code_generations_forms

# @login_required
# def barcode_qrcode_generation_view(request):
#     if request.method == 'POST':
#         form = barcode_and_qr_code_generations_forms.BarcodeQRcodeGenarationsForm(request.POST)
#         if form.is_valid():
#             machine_type = form.cleaned_data['machine_type']
#             machines = form.cleaned_data['machine']
#             production_unit = form.cleaned_data['production_unit']
#             type_choice = form.cleaned_data['type']

#             # TODO: Generate barcode/QR code logic here (e.g. loop over machines)

#             messages.success(request, "QR/Barcode generation successful.")
#             return redirect('success_url')  # Replace with your success page
#         else:
#             messages.error(request, "Please fix the errors below.")
#     else:
#         form = barcode_and_qr_code_generations_forms.BarcodeQRcodeGenarationsForm()
#     context={
#         'form': form
#     }
#     return render(request, 'ie_app/barcode_qrcode/create.html', context)
import io
import base64
import qrcode
from barcode import Code128
from barcode.writer import ImageWriter
from django.shortcuts import render
from django.contrib import messages
from django.contrib.auth.decorators import login_required

from ..forms import barcode_and_qr_code_generations_forms
from ..models import machine_models,user_management_models


@login_required
def barcode_qrcode_generation_view(request):

    try:
        user_obj = user_management_models.IEUsers.objects.get(user=request.user)
    except:
        user_obj = None
        if request.user.is_superuser or request.user.ie_support_user:
            pass
        else:
            return render(request, 'permission_app/permission_denied/account_index.html')
    
    if request.user.is_superuser or request.user.ie_support_user or user_obj.user_type == 'central_user':
            if request.method == 'POST':
                form = barcode_and_qr_code_generations_forms.CentralAdminBarcodeQRcodeGenarationsForm(request.POST)
                
                if form.is_valid():
                    machine_type = form.cleaned_data['machine_type']
                    machines = form.cleaned_data['machine']  # Must be multiple
                    production_unit = form.cleaned_data['production_unit']
                    type_choice = form.cleaned_data['type']  # 'qrcode', 'barcode', or 'both'

                    generated_items = []

                    for machine in machines:
                        item = {'machine': machine}
                        # Generate QR Code with machine detail URL
                        
                        if type_choice == 'barcode':
                            try:
                                barcode_buffer = io.BytesIO()
                                barcode = Code128(str(machine), writer=ImageWriter())
                                barcode.write(barcode_buffer)
                                item['barcode'] = base64.b64encode(barcode_buffer.getvalue()).decode('utf-8')
                            except Exception as e:
                                item['barcode'] = None

                        else: 
                            try:
                                machine_detail_url = request.build_absolute_uri(
                                    f"/ie/machine-management/machines/single-details/{machine.id}/"
                                )

                                qr = qrcode.QRCode(
                                    version=1,
                                    error_correction=qrcode.constants.ERROR_CORRECT_L,
                                    box_size=10,
                                    border=4,
                                )
                        
                                qr.add_data(machine_detail_url)
                                qr.make(fit=True)
                                img = qr.make_image(fill="black", back_color="white")
                                qr_buffer = io.BytesIO()
                                img.save(qr_buffer, format='PNG')
                                item['qr'] = [base64.b64encode(qr_buffer.getvalue()).decode('utf-8'),machine]
                            except Exception as e:
                                item['qr'] = None

                        # Generate Barcode
                    
                        generated_items.append(item)

                    context = {
                        'generated_items': generated_items,
                        'type_choice': type_choice,
                    }
                    return render(request, 'ie_app/barcode_qrcode/printable_output.html', context)
                else:
                    messages.error(request, "Please fix the errors below.")
            else:
                form = barcode_and_qr_code_generations_forms.CentralAdminBarcodeQRcodeGenarationsForm()

            return render(request, 'ie_app/barcode_qrcode/create.html', {'form': form})
    
    elif user_obj.user_type == "factory_admin":
        if request.method == 'POST':
                form = barcode_and_qr_code_generations_forms.FactoryAdminBarcodeQRcodeGenarationsForm(request.POST)
                form.fields['machine'].queryset = machine_models.Machines.objects.filter(production_unit=user_obj.production_unit)
                if form.is_valid():
                    machine_type = form.cleaned_data['machine_type']
                    machines = form.cleaned_data['machine']  # Must be multiple
                    production_unit = user_obj.production_unit
                    type_choice = form.cleaned_data['type']  # 'qrcode', 'barcode', or 'both'

                    generated_items = []

                    for machine in machines:
                        item = {'machine': machine}
                        # Generate QR Code with machine detail URL
                        
                        if type_choice == 'barcode':
                            try:
                                barcode_buffer = io.BytesIO()
                                barcode = Code128(str(machine), writer=ImageWriter())
                                barcode.write(barcode_buffer)
                                item['barcode'] = base64.b64encode(barcode_buffer.getvalue()).decode('utf-8')
                            except Exception as e:
                                item['barcode'] = None

                        else: 
                            try:
                                machine_detail_url = request.build_absolute_uri(
                                    f"/ie/machine-management/machines/single-details/{machine.id}/"
                                )

                                qr = qrcode.QRCode(
                                    version=1,
                                    error_correction=qrcode.constants.ERROR_CORRECT_L,
                                    box_size=10,
                                    border=4,
                                )
                        
                                qr.add_data(machine_detail_url)
                                qr.make(fit=True)
                                img = qr.make_image(fill="black", back_color="white")
                                qr_buffer = io.BytesIO()
                                img.save(qr_buffer, format='PNG')
                                item['qr'] = [base64.b64encode(qr_buffer.getvalue()).decode('utf-8'),machine]
                            except Exception as e:
                                item['qr'] = None

                        # Generate Barcode
                    
                        generated_items.append(item)

                    context = {
                        'generated_items': generated_items,
                        'type_choice': type_choice,
                    }
                    return render(request, 'ie_app/barcode_qrcode/printable_output.html', context)
                else:
                    messages.error(request, "Please fix the errors below.")
        else:
            form = barcode_and_qr_code_generations_forms.FactoryAdminBarcodeQRcodeGenarationsForm()
            form.fields['machine'].queryset = machine_models.Machines.objects.filter(production_unit=user_obj.production_unit)

        return render(request, 'ie_app/barcode_qrcode/create.html', {'form': form, 'user_obj':user_obj})
