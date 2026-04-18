from django.shortcuts import render
import threading
class SampleMiddleware(object):
    
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        response = self.get_response(request)
        return response

    def process_view(self, request, view_func, view_args, view_kwargs):
        
        if request.path =='/sample/':
            
            if request.user.sample_user_type == 'sample_not_user':
                return render(request, 'permission_app/permission_denied/merchant_index.html')
        
        else:
            return None                          
        



_thread_locals = threading.local()

def get_current_request():
    return getattr(_thread_locals, 'request', None)

class ThreadLocalMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        _thread_locals.request = request
        response = self.get_response(request)
        return response