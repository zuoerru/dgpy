from django.urls import path
from . import views

app_name = 'nvd'
urlpatterns = [
    path('', views.index, name='index'),
]