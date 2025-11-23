import pandas as pd
from django.core.management.base import BaseCommand
from django.utils import timezone
from segmentation.models import Customer, Transaction
from datetime import datetime
import numpy as np

class Command(BaseCommand):
    help = 'Loads the Online Retail CSV dataset into the database'

    def add_arguments(self, parser):
        parser.add_argument('csv_file', type=str, help='Path to the CSV file')

    def handle(self, *args, **kwargs):
        file_path = kwargs['csv_file']
        self.stdout.write(f"Reading CSV from {file_path}...")

        # Load CSV (encoding is often 'latin1' for UCI dataset)
        try:
            df = pd.read_csv(file_path, encoding='latin1')
        except UnicodeDecodeError:
            df = pd.read_csv(file_path, encoding='utf-8')

        # 1. Clean Data
        # Drop rows without CustomerID
        df.dropna(subset=['CustomerID'], inplace=True)
        
        # Convert CustomerID to string (remove .0)
        df['CustomerID'] = df['CustomerID'].astype(int).astype(str)
        
        # Parse Dates (UCI format usually: 12/1/2010 8:26)
        self.stdout.write("Parsing dates...")
        df['InvoiceDate'] = pd.to_datetime(df['InvoiceDate'])

        # 2. Create Customers (Unique)
        unique_customers = df['CustomerID'].unique()
        self.stdout.write(f"Found {len(unique_customers)} unique customers.")
        
        existing_ids = set(Customer.objects.values_list('customer_id', flat=True))
        new_customers = [
            Customer(customer_id=cid) 
            for cid in unique_customers 
            if cid not in existing_ids
        ]
        
        if new_customers:
            self.stdout.write(f"Creating {len(new_customers)} new customer records...")
            Customer.objects.bulk_create(new_customers, batch_size=1000)

        # 3. Create Transactions
        # To speed this up, we map Customer objects to IDs in memory
        customer_map = {c.customer_id: c for c in Customer.objects.all()}
        
        transactions_to_create = []
        self.stdout.write("Processing transactions...")
        
        count = 0
        for _, row in df.iterrows():
            # Skip if quantity is negative (returns) - Optional logic depending on business rule
            if row['Quantity'] <= 0:
                continue

            cust = customer_map.get(row['CustomerID'])
            if not cust:
                continue

            transactions_to_create.append(
                Transaction(
                    customer=cust,
                    invoice_no=str(row['InvoiceNo']),
                    stock_code=str(row['StockCode']),
                    description=str(row['Description'])[:255],
                    quantity=row['Quantity'],
                    invoice_date=timezone.make_aware(row['InvoiceDate']) if row['InvoiceDate'].tzinfo is None else row['InvoiceDate'],
                    unit_price=row['UnitPrice'],
                    country=row['Country']
                )
            )
            
            # Bulk create in batches to manage memory
            if len(transactions_to_create) >= 5000:
                Transaction.objects.bulk_create(transactions_to_create)
                transactions_to_create = []
                count += 5000
                self.stdout.write(f"Processed {count} transactions...")

        # Save remaining
        if transactions_to_create:
            Transaction.objects.bulk_create(transactions_to_create)

        self.stdout.write(self.style.SUCCESS('Data ingestion complete!'))