from django.urls import path
from .views import MainFunctionView, Login, Logout

urlpatterns = [
    path('', MainFunctionView.as_view(), name='home'),
    
    path('login/', Login.as_view(), name='login'),
    path('logout/', Logout.as_view(), name='logout'),
]