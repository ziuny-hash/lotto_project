from django.urls import path
from . import views

urlpatterns = [
    path('', views.lotto_main, name='lotto_main'),
]