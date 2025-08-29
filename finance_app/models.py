from django.db import models
from django.contrib.auth.models import User
from django.core.validators import MinValueValidator
from decimal import Decimal
from django.utils import timezone
from datetime import date, timedelta
from django.db.models import Sum

# REMOVE THIS LINE: from finance_app import views

class Category(models.Model):
    name = models.CharField(max_length=100)
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='categories')
    type_choices = [
        ('income', 'Income'),
        ('expense', 'Expense'),
    ]
    type = models.CharField(max_length=10, choices=type_choices, default='expense')
    
    class Meta:
        unique_together = ('user', 'name')
        verbose_name_plural = "Categories"
    
    def __str__(self):
        return f"{self.name} ({self.type})"

class Transaction(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='transactions')
    amount = models.DecimalField(max_digits=10, decimal_places=2, validators=[MinValueValidator(Decimal('0.01'))])
    category = models.ForeignKey(Category, on_delete=models.CASCADE, related_name='transactions')
    description = models.CharField(max_length=200, blank=True)
    date = models.DateField()
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    type_choices = [
        ('income', 'Income'),
        ('expense', 'Expense'),
    ]
    type = models.CharField(max_length=10, choices=type_choices, default='expense')
    
    def __str__(self):
        return f"{self.user.username} - {self.amount} - {self.category.name} - {self.date}"
    
    def save(self, *args, **kwargs):
        # Set the type based on the category
        self.type = self.category.type
        super().save(*args, **kwargs)

class Budget(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    category = models.ForeignKey(Category, on_delete=models.CASCADE)
    amount = models.DecimalField(max_digits=12, decimal_places=2)
    period = models.CharField(max_length=10, choices=[
        ('weekly', 'Weekly'),
        ('monthly', 'Monthly'),
        ('quarterly', 'Quarterly'),
        ('yearly', 'Yearly')
    ], default='monthly')
    start_date = models.DateField()
    end_date = models.DateField(null=True, blank=True)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        unique_together = ('user', 'category', 'period')
    
    def __str__(self):
        return f"{self.user.username} - {self.category.name} - {self.amount} - {self.period}"
    
    def spent_amount(self):
        today = timezone.now().date()
        if self.period == 'weekly':
            start_date = today - timedelta(days=today.weekday())
            end_date = start_date + timedelta(days=6)
        elif self.period == 'monthly':
            start_date = today.replace(day=1)
            end_date = (start_date + timedelta(days=32)).replace(day=1) - timedelta(days=1)
        elif self.period == 'quarterly':
            quarter = (today.month - 1) // 3 + 1
            start_date = date(today.year, 3 * quarter - 2, 1)
            end_date = (date(today.year, 3 * quarter + 1, 1) - timedelta(days=1))
        else:  # yearly
            start_date = date(today.year, 1, 1)
            end_date = date(today.year, 12, 31)
        
        spent = Transaction.objects.filter(
            user=self.user,
            category=self.category,
            date__range=[start_date, end_date],
            type='expense'
        ).aggregate(Sum('amount'))['amount__sum'] or 0
        
        return spent
    
    def remaining_amount(self):
        return self.amount - self.spent_amount()
    
    def percentage_spent(self):
        if self.amount == 0:
            return 0
        return (self.spent_amount() / self.amount) * 100

class BillReminder(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    name = models.CharField(max_length=200)
    amount = models.DecimalField(max_digits=12, decimal_places=2)
    due_date = models.DateField()
    category = models.ForeignKey(Category, on_delete=models.CASCADE)
    is_paid = models.BooleanField(default=False)
    reminder_days_before = models.IntegerField(default=3)
    notes = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"{self.name} - {self.amount} - Due: {self.due_date}"
    
    def is_overdue(self):
        return not self.is_paid and self.due_date < timezone.now().date()
    
    def days_until_due(self):
        return (self.due_date - timezone.now().date()).days