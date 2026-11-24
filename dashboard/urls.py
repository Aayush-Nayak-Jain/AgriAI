from django.urls import path
from . import views

urlpatterns = [
    path('', views.diagnostic_view, name='diagnostic'),
    path('history/', views.history_view, name='history'),
    path('clear-history/', views.clear_history_view, name='clear_history'),
    path('guide/', views.guide_view, name='guide'),
    path('login/', views.login_view, name='login'),
    path('register/', views.register_view, name='register'),
    path('logout/', views.logout_view, name='logout'),
    path('api/preset/<str:preset_key>/', views.preset_api_view, name='preset_api'),
]
