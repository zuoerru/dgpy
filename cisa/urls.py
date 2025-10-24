from django.urls import path
from . import views

app_name = 'cisa'
urlpatterns = [
    path('', views.index, name='index'),
    path('manual-update/', views.manual_update, name='manual_update'),
    path('update-logs/', views.get_update_logs, name='update_logs'),
    path('get-data/', views.get_cisa_data, name='get_cisa_data'),
]