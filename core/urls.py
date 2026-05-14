from django.urls import path
from . import views


urlpatterns = [
    path('scan/<int:session_id>/', views.scan_qr, name='scan'),
    path('confirm/<int:session_id>/', views.confirm_attendance, name='confirm'),
    path('thankyou/', views.thankyou, name='thankyou'),

    path('dashboard/', views.dashboard, name='dashboard'),

    path('admin/sessions/', views.admin_sessions, name='admin_sessions'),
    path('admin/sessions/<int:session_id>/', views.admin_attendance, name='admin_attendance'),

    path('public/<uuid:code>/', views.public_attendance, name='public_attendance'),
]
