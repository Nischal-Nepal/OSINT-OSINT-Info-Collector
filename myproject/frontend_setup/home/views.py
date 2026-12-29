

from django.views import View
from django.shortcuts import redirect

class Home(View):
    def get(self, request):
        return redirect('investigation_dashboard')
    
class Login(View):
    def get(swlf, request):
        return render(request, )

