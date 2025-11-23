# segmentation/views.py

from django.shortcuts import render, redirect, get_object_or_404
from django.db.models import Sum, Count
from django.contrib import messages
from .models import Customer, Transaction
import pandas as pd
import plotly.express as px
from plotly.offline import plot

# UPDATE IMPORT: Use pipelines instead of clustering
from ml_models.rfm import calculate_rfm
from ml_models.pipelines import ClusterPipeline 
from .tasks import run_segmentation_task # Optional: if using Celery

# segmentation/views.py

# segmentation/views.py

def dashboard(request):
    # 1. KPI Summary
    total_customers = Customer.objects.count()
    total_revenue = Customer.objects.aggregate(Sum('monetary'))['monetary__sum'] or 0
    
    # 2. Segment Distribution
    segment_counts = Customer.objects.values('segment_label').annotate(count=Count('id'))
    
    # 3. Prepare Plotly Chart
    # Filter out 'Uncategorized' so the chart looks clean
    qs = Customer.objects.exclude(segment_label='Uncategorized').values('recency', 'frequency', 'monetary', 'segment_label')[:2000]
    df = pd.DataFrame(list(qs))
    
    plot_div = ""
    
    if not df.empty:
        # Convert Decimal to Float (Crucial step)
        df['recency'] = df['recency'].astype(float)
        df['frequency'] = df['frequency'].astype(float)
        df['monetary'] = df['monetary'].astype(float)

        # Create the 3D Scatter Plot
        fig = px.scatter_3d(df, x='recency', y='frequency', z='monetary',
                            color='segment_label', opacity=0.7,
                            title="3D Customer Segmentation",
                            height=600) # Increased height for better visibility
        
        # --- THE FIX IS HERE: Change include_plotlyjs to True ---
        plot_div = plot(fig, output_type='div', include_plotlyjs=True)
        # --------------------------------------------------------

    context = {
        'total_customers': total_customers,
        'total_revenue': total_revenue,
        'plot_div': plot_div,
        'segment_counts': segment_counts
    }
    return render(request, 'segmentation/dashboard.html', context)

# NEW VIEW FUNCTION
def customer_detail(request, customer_id):
    customer = get_object_or_404(Customer, customer_id=customer_id)
    transactions = customer.transactions.all().order_by('-invoice_date')[:50] # Show last 50
    
    context = {
        'customer': customer,
        'transactions': transactions
    }
    return render(request, 'segmentation/customer_detail.html', context)

# segmentation/views.py

def trigger_training(request):
    # IMPORT TASK FUNCTION DIRECTLY
    from .tasks import run_segmentation_task
    
    # RUN SYNCHRONOUSLY (Blocking mode - no Redis needed)
    # This will freeze the browser for a few seconds while it calculates
    result = run_segmentation_task() 
    
    messages.success(request, f"Training Complete: {result}")
    return redirect('dashboard')