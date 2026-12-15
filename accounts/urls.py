from django.urls import path
from . import views

urlpatterns = [
    path('', views.portal_home_view, name='portal_home'),
    path('register/', views.register_view, name='register'),
    path('login/', views.student_login_view, name='login'),
    path('login/student/', views.student_login_view, name='student_login'),
    path('login/admin/', views.admin_login_view, name='admin_login'),
    path('logout/', views.logout_view, name='logout'),
    path('access-denied/', views.access_denied_view, name='access_denied'),
]