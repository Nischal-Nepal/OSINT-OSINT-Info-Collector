from django.views import View
from django.shortcuts import render, redirect
from django.contrib.auth import authenticate, login, logout
from django.contrib import messages


class MainFunctionView(View):
    def get(self, request):
        return render(request, 'admin_base.html')


class Login(View):

    def get(self, request):
        return render(request, "authentication/login.html")

    def post(self, request):
        username = request.POST.get('username')
        password = request.POST.get('password')

        user = authenticate(request, username=username, password=password)

        if user is not None:
            login(request, user)
            return redirect('home')  # yo URL name hunu parxa
        else:
            messages.error(request, "Invalid username or password")
            return redirect('login')


class Logout(View):
    def get(self, request):
        logout(request)
        return redirect('login')