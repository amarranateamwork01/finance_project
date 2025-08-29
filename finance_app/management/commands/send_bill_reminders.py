from django.core.management.base import BaseCommand
from django.core.mail import send_mail
from django.conf import settings
from django.utils import timezone
from finance_app.models import BillReminder
from datetime import timedelta

class Command(BaseCommand):
    help = 'Send email reminders for upcoming bills'
    
    def handle(self, *args, **options):
        today = timezone.now().date()
        upcoming_bills = BillReminder.objects.filter(
            is_paid=False,
            due_date__gte=today,
            due_date__lte=today + timedelta(days=7)
        )
        
        for bill in upcoming_bills:
            days_until_due = (bill.due_date - today).days
            
            if days_until_due <= bill.reminder_days_before:
                # Send email reminder
                subject = f'Reminder: {bill.name} due on {bill.due_date}'
                message = f'''
Hello {bill.user.username},

This is a reminder that your bill "{bill.name}" for ${bill.amount} 
is due on {bill.due_date}.

Category: {bill.category.name}
Notes: {bill.notes or 'No additional notes'}

Please make sure to pay this bill on time.

Best regards,
Financial Tracker Team
'''
                
                try:
                    send_mail(
                        subject,
                        message,
                        settings.DEFAULT_FROM_EMAIL,
                        [bill.user.email],
                        fail_silently=False,
                    )
                    self.stdout.write(
                        self.style.SUCCESS(f'Sent reminder for {bill.name} to {bill.user.email}')
                    )
                except Exception as e:
                    self.stdout.write(
                        self.style.ERROR(f'Failed to send reminder for {bill.name}: {str(e)}')
                    )