from django.shortcuts import render,redirect
from accounts_app.models import organization_models,f_nd_b_user_models
class AccountMiddleware(object):
    
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        response = self.get_response(request)
        return response

    def process_view(self, request, view_func, view_args, view_kwargs):
        
        if request.path =='/account-home/':
            if request.user.account_user_type == False:
                try:
                    temp_user=f_nd_b_user_models.AccountAllUsers.objects.get(user=request.user)
                except:
                    return render(request, 'permission_app/permission_denied/account_index.html')
                if temp_user:
                    if temp_user.module.name =='f_nd_b':
                        return redirect('finance_and_banking-dashboard')
                    elif temp_user.module.name =='payroll':
                        return redirect('payroll-dashboard')
                    elif temp_user.module.name =='petty_cash':
                        return redirect('petty-cash-deshboard')
                    elif temp_user.module.name =='vat_nd_tax':
                        return redirect('vat-and-tax-deshboard')
                else:
                    return render(request, 'permission_app/permission_denied/account_index.html')
        
        else:
            return None                          