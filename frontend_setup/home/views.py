

from django.views import View
from django.shortcuts import render

class Home(View):
    def get(self, request):
        return render(request, 'index.html')
    
class Login(View):
    def get(swlf, request):
        return render(request, )

