from django.contrib import admin
from .models import Customer, Transaction, SegmentDescription

@admin.register(Customer)
class CustomerAdmin(admin.ModelAdmin):
    list_display = ('customer_id', 'segment_label', 'recency', 'frequency', 'monetary')
    search_fields = ('customer_id', 'email')
    list_filter = ('segment_label',)

@admin.register(Transaction)
class TransactionAdmin(admin.ModelAdmin):
    list_display = ('invoice_no', 'customer', 'invoice_date', 'total_price')
    list_filter = ('invoice_date', 'country')
    
    def total_price(self, obj):
        return obj.get_total_price()

admin.site.register(SegmentDescription)