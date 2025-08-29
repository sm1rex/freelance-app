from django.urls import path
from . import views
from . import convert  # Import convert.py module here

urlpatterns = [
    path('', views.home, name='home'),
    path('dashboard/', views.dashboard, name='dashboard'),
    path('register/', views.register, name='register'),
    path('login/', views.login_view, name='login'),
    path('logout/', views.logout_view, name='user_logout'),
    path('jobs/', views.job_list, name='job_list'),
    path('jobs/create/', views.job_create, name='job_create'),
    path('jobs/<int:job_id>/', views.job_detail, name='job_detail'),
    path('jobs/<int:job_id>/mark_paid/', views.mark_paid, name='mark_paid'),
    path('jobs/<int:job_id>/mark_delivered/', views.mark_delivered, name='mark_delivered'),
    path('jobs/<int:job_id>/mark_received/', views.mark_received, name='mark_received'),
    path('messages/', views.conversation_list, name='conversation_list'),
    path('messages/<int:user_id>/', views.conversation_detail, name='conversation_detail'),
    path('convert/', convert.convert_currency_view, name='convert'),  # Add this line for the convert page
    path('messages/job/<int:job_id>/', views.conversation_with_client, name='conversation_with_client'),

]

