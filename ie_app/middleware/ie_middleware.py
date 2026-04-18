from django.shortcuts import render

class IEMiddleware(object):
    
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        response = self.get_response(request)
        return response

    def process_view(self, request, view_func, view_args, view_kwargs):
        
        if request.path =='/ie/':
            
            if request.user.ie_users==False:
                return render(request, 'permission_app/permission_denied/merchant_index.html')
        
        else:
            return None                          