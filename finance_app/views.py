# finance_app/views.py
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.http import HttpResponseForbidden, JsonResponse
from django.views.decorators.http import require_POST
from django.db.models import Sum, Q
from django.utils import timezone
from datetime import datetime, date, timedelta
from dateutil.relativedelta import relativedelta  # pyright: ignore[reportMissingModuleSource] 
from decimal import Decimal

from .models import Transaction, Category, Budget, BillReminder  # Add new models
from .forms import UserRegisterForm, TransactionForm, CategoryForm, BudgetForm, BillReminderForm  # Add new forms
from .utils.export_utils import export_transactions_csv, export_transactions_excel, export_transactions_pdf
from .utils.import_utils import import_transactions_csv

def home(request):
    if request.user.is_authenticated:
        return redirect('dashboard')
    return render(request, 'finance_app/home.html')

def register(request):
    if request.method == 'POST':
        form = UserRegisterForm(request.POST)
        if form.is_valid():
            form.save()
            username = form.cleaned_data.get('username')
            messages.success(request, f'Account created for {username}! You can now log in.')
            return redirect('login')
    else:
        form = UserRegisterForm()
    return render(request, 'finance_app/register.html', {'form': form})

@login_required
def dashboard(request):
    # Get current month's transactions
    today = timezone.now().date()
    start_of_month = today.replace(day=1)
    
    # Calculate total income and expenses for the month
    monthly_income = Transaction.objects.filter(
        user=request.user, 
        type='income',
        date__gte=start_of_month
    ).aggregate(Sum('amount'))['amount__sum'] or 0
    
    monthly_expenses = Transaction.objects.filter(
        user=request.user, 
        type='expense',
        date__gte=start_of_month
    ).aggregate(Sum('amount'))['amount__sum'] or 0
    
    # Calculate balance
    balance = monthly_income - monthly_expenses
    
    # Recent transactions
    recent_transactions = Transaction.objects.filter(user=request.user).order_by('-date')[:5]
    
    context = {
        'monthly_income': monthly_income,
        'monthly_expenses': monthly_expenses,
        'balance': balance,
        'recent_transactions': recent_transactions,
    }
    
    return render(request, 'finance_app/dashboard.html', context)

@login_required
def transaction_list(request):
    transactions = Transaction.objects.filter(user=request.user).order_by('-date')
    return render(request, 'finance_app/transaction_list.html', {'transactions': transactions})

@login_required
def add_transaction(request):
    if request.method == 'POST':
        form = TransactionForm(request.user, request.POST)
        if form.is_valid():
            transaction = form.save(commit=False)
            transaction.user = request.user
            transaction.save()
            messages.success(request, 'Transaction added successfully!')
            return redirect('transaction_list')
    else:
        form = TransactionForm(request.user)
    return render(request, 'finance_app/transaction_form.html', {'form': form, 'title': 'Add Transaction'})

@login_required
def edit_transaction(request, pk):
    transaction = get_object_or_404(Transaction, pk=pk, user=request.user)
    if request.method == 'POST':
        form = TransactionForm(request.user, request.POST, instance=transaction)
        if form.is_valid():
            form.save()
            messages.success(request, 'Transaction updated successfully!')
            return redirect('transaction_list')
    else:
        form = TransactionForm(request.user, instance=transaction)
    return render(request, 'finance_app/transaction_form.html', {'form': form, 'title': 'Edit Transaction'})

@login_required
def delete_transaction(request, pk):
    transaction = get_object_or_404(Transaction, pk=pk, user=request.user)
    if request.method == 'POST':
        transaction.delete()
        messages.success(request, 'Transaction deleted successfully!')
        return redirect('transaction_list')
    return render(request, 'finance_app/transaction_confirm_delete.html', {'transaction': transaction})

@login_required
def category_list(request):
    categories = Category.objects.filter(user=request.user)
    return render(request, 'finance_app/category_list.html', {'categories': categories})

@login_required
def add_category(request):
    if request.method == 'POST':
        form = CategoryForm(request.POST)
        if form.is_valid():
            category = form.save(commit=False)
            category.user = request.user
            category.save()
            messages.success(request, 'Category added successfully!')
            return redirect('category_list')
    else:
        form = CategoryForm()
    return render(request, 'finance_app/category_form.html', {'form': form, 'title': 'Add Category'})

@login_required
def delete_category(request, pk):
    category = get_object_or_404(Category, pk=pk, user=request.user)
    if request.method == 'POST':
        category.delete()
        messages.success(request, 'Category deleted successfully!')
        return redirect('category_list')
    return render(request, 'finance_app/category_confirm_delete.html', {'category': category})

@login_required
def reports(request):
    # Default to current month
    today = timezone.now().date()
    start_of_month = today.replace(day=1)
    
    # Get filter parameters
    report_type = request.GET.get('type', 'monthly')
    year = int(request.GET.get('year', today.year))
    month = int(request.GET.get('month', today.month))
    
    # Calculate date range based on report type
    if report_type == 'monthly':
        start_date = datetime(year, month, 1).date()
        if month == 12:
            end_date = datetime(year, month, 31).date()
        else:
            end_date = datetime(year, month+1, 1).date() - timedelta(days=1)
    else:  # yearly
        start_date = datetime(year, 1, 1).date()
        end_date = datetime(year, 12, 31).date()
    
    # Get transactions in date range
    transactions = Transaction.objects.filter(
        user=request.user,
        date__gte=start_date,
        date__lte=end_date
    )
    
    # Calculate totals
    income = transactions.filter(type='income').aggregate(Sum('amount'))['amount__sum'] or 0
    expenses = transactions.filter(type='expense').aggregate(Sum('amount'))['amount__sum'] or 0
    balance = income - expenses
    
    # Category breakdown
    category_breakdown = transactions.values('category__name', 'type').annotate(total=Sum('amount'))
    
    context = {
        'income': income,
        'expenses': expenses,
        'balance': balance,
        'category_breakdown': category_breakdown,
        'start_date': start_date,
        'end_date': end_date,
        'report_type': report_type,
        'selected_year': year,
        'selected_month': month,
    }
    
    return render(request, 'finance_app/reports.html', context)
@login_required
def delete_category(request, pk):
    category = get_object_or_404(Category, pk=pk, user=request.user)
    
    if request.method == 'POST':
        # Check if category has transactions
        if category.transactions.exists():
            messages.error(request, f'Cannot delete "{category.name}" because it has transactions associated with it.')
            return redirect('category_list')
        
        category.delete()
        messages.success(request, f'Category "{category.name}" deleted successfully!')
        return redirect('category_list')
    
    # If it's a GET request, show confirmation page
    return render(request, 'finance_app/category_confirm_delete.html', {'category': category})

@login_required
def budget_list(request):
    budgets = Budget.objects.filter(user=request.user).order_by('-is_active', 'category__name')
    return render(request, 'finance_app/budget_list.html', {'budgets': budgets})

@login_required
def add_budget(request):
    if request.method == 'POST':
        form = BudgetForm(request.user, request.POST)
        if form.is_valid():
            budget = form.save(commit=False)
            budget.user = request.user
            budget.save()
            messages.success(request, 'Budget created successfully!')
            return redirect('budget_list')
    else:
        form = BudgetForm(request.user)
    return render(request, 'finance_app/budget_form.html', {'form': form, 'title': 'Add Budget'})

@login_required
def edit_budget(request, pk):
    budget = get_object_or_404(Budget, pk=pk, user=request.user)
    if request.method == 'POST':
        form = BudgetForm(request.user, request.POST, instance=budget)
        if form.is_valid():
            form.save()
            messages.success(request, 'Budget updated successfully!')
            return redirect('budget_list')
    else:
        form = BudgetForm(request.user, instance=budget)
    return render(request, 'finance_app/budget_form.html', {'form': form, 'title': 'Edit Budget'})

@login_required
def delete_budget(request, pk):
    budget = get_object_or_404(Budget, pk=pk, user=request.user)
    if request.method == 'POST':
        budget.delete()
        messages.success(request, 'Budget deleted successfully!')
        return redirect('budget_list')
    return render(request, 'finance_app/budget_confirm_delete.html', {'budget': budget})

@login_required
def bill_reminder_list(request):
    reminders = BillReminder.objects.filter(user=request.user).order_by('due_date')
    return render(request, 'finance_app/bill_reminder_list.html', {'reminders': reminders})

@login_required
def add_bill_reminder(request):
    if request.method == 'POST':
        form = BillReminderForm(request.user, request.POST)
        if form.is_valid():
            reminder = form.save(commit=False)
            reminder.user = request.user
            reminder.save()
            messages.success(request, 'Bill reminder created successfully!')
            return redirect('bill_reminder_list')
    else:
        form = BillReminderForm(request.user)
    return render(request, 'finance_app/bill_reminder_form.html', {'form': form, 'title': 'Add Bill Reminder'})

@login_required
def edit_bill_reminder(request, pk):
    reminder = get_object_or_404(BillReminder, pk=pk, user=request.user)
    if request.method == 'POST':
        form = BillReminderForm(request.user, request.POST, instance=reminder)
        if form.is_valid():
            form.save()
            messages.success(request, 'Bill reminder updated successfully!')
            return redirect('bill_reminder_list')
    else:
        form = BillReminderForm(request.user, instance=reminder)
    return render(request, 'finance_app/bill_reminder_form.html', {'form': form, 'title': 'Edit Bill Reminder'})

@login_required
def mark_bill_paid(request, pk):
    reminder = get_object_or_404(BillReminder, pk=pk, user=request.user)
    if request.method == 'POST':
        reminder.is_paid = True
        reminder.save()
        messages.success(request, 'Bill marked as paid!')
    return redirect('bill_reminder_list')

@login_required
def delete_bill_reminder(request, pk):
    reminder = get_object_or_404(BillReminder, pk=pk, user=request.user)
    if request.method == 'POST':
        reminder.delete()
        messages.success(request, 'Bill reminder deleted successfully!')
        return redirect('bill_reminder_list')
    return render(request, 'finance_app/bill_reminder_confirm_delete.html', {'reminder': reminder})
@login_required
def advanced_reports(request):
    # Get filter parameters
    report_type = request.GET.get('type', 'monthly')
    year = int(request.GET.get('year', timezone.now().year))
    month = int(request.GET.get('month', timezone.now().month))
    category_id = request.GET.get('category', '')
    
    # Calculate date range
    if report_type == 'yearly':
        start_date = date(year, 1, 1)
        end_date = date(year, 12, 31)
        period_format = '%Y'
        group_by = 'year'
    else:  # monthly
        start_date = date(year, month, 1)
        if month == 12:
            end_date = date(year, month, 31)
        else:
            end_date = date(year, month + 1, 1) - timedelta(days=1)
        period_format = '%Y-%m'
        group_by = 'month'
    
    # Get transactions
    transactions = Transaction.objects.filter(
        user=request.user,
        date__range=[start_date, end_date]
    )
    
    if category_id:
        transactions = transactions.filter(category_id=category_id)
    
    # Calculate totals
    income = transactions.filter(type='income').aggregate(Sum('amount'))['amount__sum'] or 0
    expenses = transactions.filter(type='expense').aggregate(Sum('amount'))['amount__sum'] or 0
    net_income = income - expenses
    
    # Category breakdown
    category_breakdown = transactions.values('category__name', 'type').annotate(
        total=Sum('amount')
    ).order_by('-total')
    
    # Monthly trends (last 6 months)
    today = timezone.now().date()
    six_months_ago = today - timedelta(days=180)
    
    monthly_trends = Transaction.objects.filter(
        user=request.user,
        date__gte=six_months_ago
    ).extra(
        select={'period': f"strftime('{period_format}', date)"}
    ).values('period', 'type').annotate(
        total=Sum('amount')
    ).order_by('period')
    
    # Prepare data for charts
    income_trends = [0] * 6
    expense_trends = [0] * 6
    months = []
    
    for i in range(6):
        month_date = today - relativedelta(months=5-i)
        months.append(month_date.strftime('%b %Y'))
        
        for trend in monthly_trends:
            trend_date = datetime.strptime(trend['period'], '%Y-%m').date()
            if trend_date.month == month_date.month and trend_date.year == month_date.year:
                if trend['type'] == 'income':
                    income_trends[i] = float(trend['total'])
                else:
                    expense_trends[i] = float(trend['total'])
    
    context = {
        'income': income,
        'expenses': expenses,
        'net_income': net_income,
        'category_breakdown': category_breakdown,
        'months': months,
        'income_trends': income_trends,
        'expense_trends': expense_trends,
        'report_type': report_type,
        'selected_year': year,
        'selected_month': month,
        'selected_category': category_id,
        'categories': Category.objects.filter(user=request.user),
        'start_date': start_date,
        'end_date': end_date,
    }
    
    return render(request, 'finance_app/advanced_reports.html', context)
from .utils.export_utils import export_transactions_csv, export_transactions_excel, export_transactions_pdf
from .utils.import_utils import import_transactions_csv

@login_required
def import_export(request):
    return render(request, 'finance_app/import_export.html')

@login_required
def export_transactions(request):
    format_type = request.GET.get('format', 'csv')
    date_from = request.GET.get('date_from')
    date_to = request.GET.get('date_to')
    
    transactions = Transaction.objects.filter(user=request.user)
    
    if date_from:
        transactions = transactions.filter(date__gte=date_from)
    if date_to:
        transactions = transactions.filter(date__lte=date_to)
    
    transactions = transactions.order_by('-date')
    
    if format_type == 'csv':
        return export_transactions_csv(transactions)
    elif format_type == 'excel':
        return export_transactions_excel(transactions)
    elif format_type == 'pdf':
        return export_transactions_pdf(transactions)
    else:
        messages.error(request, 'Invalid export format.')
        return redirect('import_export')

@login_required
def import_transactions(request):
    if request.method == 'POST' and request.FILES.get('file'):
        file = request.FILES['file']
        
        if file.name.endswith('.csv'):
            import_transactions_csv(request, file)
        else:
            messages.error(request, 'Please upload a CSV file.')
    
