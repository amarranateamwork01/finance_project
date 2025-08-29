from django.contrib import admin
from django.urls import path, include
from django.contrib.auth import views as auth_views
from finance_app import views

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', views.home, name='home'),
    path('dashboard/', views.dashboard, name='dashboard'),
    path('register/', views.register, name='register'),
    path('login/', auth_views.LoginView.as_view(template_name='finance_app/login.html'), name='login'),
    path('logout/', auth_views.LogoutView.as_view(template_name='finance_app/logout.html'), name='logout'),
    path('transactions/', views.transaction_list, name='transaction_list'),
    path('transactions/add/', views.add_transaction, name='add_transaction'),
    path('transactions/<int:pk>/edit/', views.edit_transaction, name='edit_transaction'),
    path('transactions/<int:pk>/delete/', views.delete_transaction, name='delete_transaction'),
    path('categories/', views.category_list, name='category_list'),
    path('categories/add/', views.add_category, name='add_category'),
    path('categories/<int:pk>/delete/', views.delete_category, name='delete_category'),
    path('reports/', views.reports, name='reports'),
    path('categories/<int:pk>/delete/', views.delete_category, name='delete_category'),
    
    path('budgets/', views.budget_list, name='budget_list'),
    path('budgets/add/', views.add_budget, name='add_budget'),
    path('budgets/<int:pk>/edit/', views.edit_budget, name='edit_budget'),
    path('budgets/<int:pk>/delete/', views.delete_budget, name='delete_budget'),
    
    # Bill Reminder URLs
    path('bill-reminders/', views.bill_reminder_list, name='bill_reminder_list'),
    path('bill-reminders/add/', views.add_bill_reminder, name='add_bill_reminder'),
    path('bill-reminders/<int:pk>/edit/', views.edit_bill_reminder, name='edit_bill_reminder'),
    path('bill-reminders/<int:pk>/delete/', views.delete_bill_reminder, name='delete_bill_reminder'),
    path('bill-reminders/<int:pk>/mark-paid/', views.mark_bill_paid, name='mark_bill_paid'),
    
    # Import/Export URLs
    path('import-export/', views.import_export, name='import_export'),
    path('export-transactions/', views.export_transactions, name='export_transactions'),
    path('import-transactions/', views.import_transactions, name='import_transactions'),
    
    # Advanced Reports
    path('advanced-reports/', views.advanced_reports, name='advanced_reports'),
]