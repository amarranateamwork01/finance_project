import csv
import pandas as pd
from datetime import datetime
from django.contrib import messages
from ..models import Transaction, Category

def import_transactions_csv(request, file):
    try:
        decoded_file = file.read().decode('utf-8').splitlines()
        reader = csv.DictReader(decoded_file)
        
        imported_count = 0
        errors = []
        
        for row_num, row in enumerate(reader, 2):  # Start from row 2 (header is row 1)
            try:
                # Get or create category
                category, created = Category.objects.get_or_create(
                    name=row['Category'],
                    user=request.user,
                    defaults={'type': 'expense' if float(row['Amount']) < 0 else 'income'}
                )
                
                # Create transaction
                Transaction.objects.create(
                    user=request.user,
                    date=datetime.strptime(row['Date'], '%Y-%m-%d').date(),
                    type=row.get('Type', 'expense' if float(row['Amount']) < 0 else 'income'),
                    category=category,
                    amount=abs(float(row['Amount'])),
                    description=row.get('Description', '')
                )
                
                imported_count += 1
                
            except Exception as e:
                errors.append(f"Row {row_num}: {str(e)}")
        
        if imported_count > 0:
            messages.success(request, f'Successfully imported {imported_count} transactions.')
        
        if errors:
            messages.warning(request, f'Encountered {len(errors)} errors during import.')
            for error in errors[:5]:  # Show first 5 errors
                messages.warning(request, error)
            if len(errors) > 5:
                messages.warning(request, f'... and {len(errors) - 5} more errors.')
                
    except Exception as e:
        messages.error(request, f'Error importing file: {str(e)}')