from django.utils import timezone
from django.db.models import Sum
from .models import Transaction

def financial_stats(request):
    if request.user.is_authenticated:
        today = timezone.now()
        current_month = today.month
        current_year = today.year
        
        # Calculate monthly income
        monthly_income = Transaction.objects.filter(
            user=request.user,
            type='income',
            date__month=current_month,
            date__year=current_year
        ).aggregate(total=Sum('amount'))['total'] or 0
        
        # Calculate monthly expenses
        monthly_expenses = Transaction.objects.filter(
            user=request.user,
            type='expense',
            date__month=current_month,
            date__year=current_year
        ).aggregate(total=Sum('amount'))['total'] or 0
        
        return {
            'current_month': current_month,
            'current_year': current_year,
            'monthly_income': monthly_income,
            'monthly_expenses': monthly_expenses,
        }
    return {}