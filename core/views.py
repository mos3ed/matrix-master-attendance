from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.utils import timezone
from datetime import timedelta
from .models import Session, Attendance
import qrcode
from io import BytesIO
import base64


# توليد QR Code
def generate_qr(session):
    img = qrcode.make(f"http://127.0.0.1:8000/scan/{session.qr_code}/")
    buffer = BytesIO()
    img.save(buffer, format="PNG")
    return base64.b64encode(buffer.getvalue()).decode()


# الصفحة الرئيسية
def home(request):
    return render(request, 'home.html')


# صفحة المسح (QR صالح فقط ساعتين)
@login_required
def scan(request, qr):
    session = get_object_or_404(Session, qr_code=qr)
    now = timezone.now()

    valid_start = session.start_time
    valid_end = session.start_time + timedelta(hours=2)

    if not (valid_start <= now <= valid_end):
        return render(request, 'expired.html', {'session': session})

    user = request.user

    context = {
        'session': session,
        'date': session.start_time.date(),
        'username': user.username,
        'first_name': user.first_name,
        'last_name': user.last_name,
    }

    return render(request, 'scan.html', context)


# تأكيد الحضور
@login_required
def confirm(request, session_id):
    session = get_object_or_404(Session, id=session_id)
    Attendance.objects.get_or_create(user=request.user, session=session)
    return redirect('thankyou')


# صفحة الشكر
def thankyou(request):
    return render(request, 'thankyou.html')


# صفحة عرض الجلسات + QR
def admin_sessions(request):
    sessions = Session.objects.all()
    for s in sessions:
        s.qr_image = generate_qr(s)
    return render(request, 'admin_sessions.html', {'sessions': sessions})


# صفحة حضور جلسة معينة
def admin_attendance(request, session_id):
    session = get_object_or_404(Session, id=session_id)
    attendance = Attendance.objects.filter(session=session)
    return render(request, 'admin_attendance.html', {'attendance': attendance})


# Dashboard
def dashboard(request):
    total_sessions = Session.objects.count()
    total_attendance = Attendance.objects.count()
    return render(request, 'dashboard.html', {
        'total_sessions': total_sessions,
        'total_attendance': total_attendance
    })


# صفحة الحضور العامة
def public_attendance(request, code):
    session = get_object_or_404(Session, public_code=code)
    attendance = Attendance.objects.filter(session=session)
    return render(request, 'public_attendance.html', {'attendance': attendance})
