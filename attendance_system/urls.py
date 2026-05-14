from django.contrib import admin
from django.urls import path
from core import views

urlpatterns = [
    path('', views.home, name='home'),

    path('scan/<uuid:qr>/', views.scan, name='scan'),
    path('confirm/<int:session_id>/', views.confirm, name='confirm'),
    path('thankyou/', views.thankyou, name='thankyou'),

    path('admin/sessions/', views.admin_sessions, name='admin_sessions'),
    path('admin/sessions/<int:session_id>/', views.admin_attendance, name='admin_attendance'),

    path('public/<uuid:code>/', views.public_attendance, name='public_attendance'),

    path('dashboard/', views.dashboard, name='dashboard'),

    path('admin/', admin.site.urls),
]
