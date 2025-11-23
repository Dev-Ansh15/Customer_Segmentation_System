from celery import shared_task
from django.core.cache import cache
from .models import Customer, Transaction
from ml_models.rfm import calculate_rfm
from ml_models.pipelines import ClusterPipeline 
import pandas as pd

@shared_task
def run_segmentation_task():
    """
    Background task to calculate RFM and retrain K-Means
    """
    print("Starting segmentation task...")
    
    # 1. Fetch Data
    qs = Transaction.objects.all().values(
        'customer__customer_id', 'invoice_no', 'invoice_date', 'quantity', 'unit_price'
    )
    df = pd.DataFrame(list(qs))
    
    if df.empty:
        return "No data to process"

    # --- FIX START: Convert Decimal to Float for Math Operations ---
    df['unit_price'] = df['unit_price'].astype(float)
    # --- FIX END ---

    df['total_price'] = df['quantity'] * df['unit_price']
    df.rename(columns={'customer__customer_id': 'customer_id'}, inplace=True)

    # 2. RFM
    rfm_df = calculate_rfm(df) 
    
    # 3. Clustering
    pipeline = ClusterPipeline(n_clusters=4)
    rfm_df, _ = pipeline.train_predict(rfm_df)
    rfm_df['segment_name'] = pipeline.get_segment_names(rfm_df)

    # 4. Bulk Update
    customers_to_update = []
    for cid, row in rfm_df.iterrows():
        try:
            c = Customer.objects.get(customer_id=cid)
            c.recency = row['recency']
            c.frequency = row['frequency']
            c.monetary = row['monetary']
            c.segment_label = row['segment_name']
            customers_to_update.append(c)
        except Customer.DoesNotExist:
            continue

    Customer.objects.bulk_update(
        customers_to_update, 
        ['recency', 'frequency', 'monetary', 'segment_label'],
        batch_size=1000
    )
    
    print("Segmentation task complete.")
    return f"Updated {len(customers_to_update)} customers"