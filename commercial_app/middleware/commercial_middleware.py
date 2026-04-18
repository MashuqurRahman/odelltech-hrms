from django.shortcuts import render

class CommercialMiddleware(object):
    
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        response = self.get_response(request)
        return response

    def process_view(self, request, view_func, view_args, view_kwargs):
        
        if request.path =='/Commercial/':
            if request.user.commercial_user_type == False:
            # if request.user.marchant_user_type == 'merchant_not_user' or request.user.marchant_user_type == 'not_user':
                return render(request, 'permission_app/permission_denied/merchant_index.html')
        
        else:
            return None                          