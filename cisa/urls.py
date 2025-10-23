from django.urls import path
from . import views

app_name = 'cisa'
urlpatterns = [
    path('', views.index, name='index'),
]