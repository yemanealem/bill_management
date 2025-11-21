from celery import shared_task
from django.core.mail import send_mail
from django.utils import timezone
from .models import Bill
from datetime import timedelta

@shared_task
def send_bill_reminders():
    upcoming_bills = Bill.objects.filter(
        status='pending',
        due_date__lte=timezone.now().date() + timedelta(days=3),
        due_date__gte=timezone.now().date()
    )
    for bill in upcoming_bills:
        send_mail(
            subject=f'Bill Due Reminder: Bill #{bill.id}',
            message=f'Dear {bill.customer.username},\n\nYour bill of {bill.amount} is due on {bill.due_date}.\nPlease make the payment at your earliest convenience.',
            from_email='your-email@gmail.com',
            recipient_list=[bill.customer.email],
            fail_silently=True,
        )