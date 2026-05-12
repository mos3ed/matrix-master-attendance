from django.shortcuts import render, get_object_or_404, redirect
from django.utils import timezone
from django.contrib.auth.decorators import login_required, user_passes_test
from django.urls import reverse
from datetime import timedelta
from .models import Session, Attendance
import qrcode
import os
from django.conf import settings


def is_admin(user):
    return user.is_staff


@login_required
@user_passes_test(is_admin)
def session_create(request):
    if request.method == 'POST':
        date_str = request.POST.get('date')
        date = timezone.datetime.strptime(date_str, '%Y-%m-%d').date()

        session = Session.objects.create(
            date=date,
            qr_expires_at=timezone.now() + timedelta(hours=2)
        )
        return redirect('session_qr_page', pk=session.id)

    return render(request, 'session_create.html')


@login_required
@user_passes_test(is_admin)
def session_qr_page(request, pk):
    session = get_object_or_404(Session, pk=pk)

    # رابط الحضور
    qr_url = request.build_absolute_uri(
        reverse('attend_session', args=[session.qr_code_token])
    )

    # مسار حفظ الصورة
    qr_path = os.path.join(settings.MEDIA_ROOT, f"qr_{session.id}.png")

    # توليد QR إذا لم يكن موجودًا
    if not os.path.exists(qr_path):
        img = qrcode.make(qr_url)
        img.save(qr_path)

    qr_image_url = settings.MEDIA_URL + f"qr_{session.id}.png"

    return render(request, 'session_qr_page.html', {
        'session': session,
        'qr_url': qr_url,
        'qr_image_url': qr_image_url,
    })


@login_required
def attend_session(request, qr_token):
    session = get_object_or_404(Session, qr_code_token=qr_token)

    if timezone.now() > session.qr_expires_at:
        return render(request, 'qr_expired.html')

    if request.method == 'POST':
        Attendance.objects.get_or_create(
            user=request.user,
            session=session
        )
        return render(request, 'thank_you.html')

    return render(request, 'confirm_attendance.html', {
        'session': session,
        'user': request.user,
    })


def external_dates(request, ext_token):
    sessions = Session.objects.all().order_by('date')
    return render(request, 'external_dates.html', {
        'sessions': sessions,
        'ext_token': ext_token,
    })


def external_students(request, ext_token, session_id):
    session = get_object_or_404(Session, id=session_id)
    attendance_list = Attendance.objects.filter(session=session).select_related('user')

    return render(request, 'external_students.html', {
        'session': session,
        'attendance_list': attendance_list,
    })
