from django.contrib import admin
from .models import Category, Transaction

@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ('name', 'user', 'type')
    list_filter = ('type', 'user')
    search_fields = ('name', 'user__username')

@admin.register(Transaction)
class TransactionAdmin(admin.ModelAdmin):
    list_display = ('user', 'amount', 'category', 'type', 'date')
    list_filter = ('type', 'date', 'category')
    search_fields = ('user__username', 'category__name', 'description')
    date_hierarchy = 'date'