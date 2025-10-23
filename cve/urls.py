from django.urls import path
from . import views

app_name = 'cve'
urlpatterns = [
    path('', views.index, name='index'),
]