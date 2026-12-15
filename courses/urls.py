from django.urls import path
from . import views

urlpatterns = [
    path('', views.dashboard_view, name='dashboard'),
    path('courses/', views.course_list_view, name='course_list'),
    path('courses/add/', views.course_create_view, name='course_create'),
    path('courses/<int:pk>/edit/', views.course_update_view, name='course_update'),
    path('courses/<int:pk>/delete/', views.course_delete_view, name='course_delete'),
    path('courses/<int:pk>/enroll/', views.enroll_course_view, name='enroll_course'),
    path('registrations/', views.my_registrations_view, name='my_registrations'),
    path('registrations/<int:pk>/drop/', views.drop_course_view, name='drop_course'),
]