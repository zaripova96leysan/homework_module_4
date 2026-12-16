from celery import shared_task
from django.core.mail import send_mail
from django.utils import timezone
from datetime import timedelta
from django.contrib.auth import get_user_model
from .models import Course, Subscription



@shared_task
def send_course_update_email(course_id):
    try:
        course = Course.objects.get(id=course_id)
    except Course.DoesNotExist:
        return f"Курс с id {course_id} не найден"

    subscriptions = Subscription.objects.filter(course=course)
    emails = [sub.user.email for sub in subscriptions if sub.user.email]

    if not emails:
        return "Нет подписчиков для отправки писем"

    for email in emails:
        send_mail(
            subject=f'Обновление курса: {course.title}',
            message=f'Материалы курса "{course.title}" были обновлены.',
            from_email='noreply@example.com',
            recipient_list=[email],
            fail_silently=False,
        )

    return f"Письма отправлены на {len(emails)} адресов"



@shared_task
def block_inactive_users():
    User = get_user_model()
    cutoff_date = timezone.now() - timedelta(days=30)

    inactive_users = User.objects.filter(
        last_login__lt=cutoff_date,
        is_active=True
    )

    count = inactive_users.update(is_active=False)

    return f"Заблокировано пользователей: {count}"