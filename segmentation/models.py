from django.db import models
from django.utils import timezone

class Customer(models.Model):
    customer_id = models.CharField(max_length=100, unique=True)
    email = models.EmailField(null=True, blank=True)
    registration_date = models.DateTimeField(default=timezone.now)
    
    # RFM & Segmentation metrics
    recency = models.FloatField(default=0)
    frequency = models.FloatField(default=0)
    monetary = models.FloatField(default=0)
    
    # The assigned segment
    segment_label = models.CharField(max_length=50, default="Uncategorized")
    clv_score = models.FloatField(default=0.0)
    
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"{self.customer_id} - {self.segment_label}"

class Transaction(models.Model):
    customer = models.ForeignKey(Customer, on_delete=models.CASCADE, related_name='transactions')
    invoice_no = models.CharField(max_length=50)
    stock_code = models.CharField(max_length=50)
    description = models.CharField(max_length=255, null=True)
    quantity = models.IntegerField()
    invoice_date = models.DateTimeField()
    unit_price = models.DecimalField(max_digits=10, decimal_places=2)
    country = models.CharField(max_length=50, default='UK')

    def get_total_price(self):
        return self.quantity * float(self.unit_price)

class SegmentDescription(models.Model):
    """Stores marketing strategies for each cluster label"""
    name = models.CharField(max_length=50)  # e.g., "Champions", "Hibernating"
    description = models.TextField()
    actionable_insight = models.TextField() # "Offer 10% discount"