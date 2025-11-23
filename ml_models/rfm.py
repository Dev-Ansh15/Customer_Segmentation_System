# ml_models/rfm.py
import pandas as pd

def calculate_rfm(transactions_df):
    # Ensure date is datetime
    transactions_df['invoice_date'] = pd.to_datetime(transactions_df['invoice_date'])
    
    # Reference date (1 day after last transaction)
    last_date = transactions_df['invoice_date'].max() + pd.Timedelta(days=1)
    
    rfm = transactions_df.groupby('customer_id').agg({
        'invoice_date': lambda x: (last_date - x.max()).days, # Recency
        'invoice_no': 'count',      # Frequency
        'total_price': 'sum'        # Monetary
    })
    
    rfm.rename(columns={
        'invoice_date': 'recency',
        'invoice_no': 'frequency',
        'total_price': 'monetary'
    }, inplace=True)
    
    # Filter valid data
    rfm = rfm[rfm['monetary'] > 0]
    return rfm