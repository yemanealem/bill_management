from django.contrib import admin
from .models import Bill, Payment, UserProfile

@admin.register(Bill)
class BillAdmin(admin.ModelAdmin):
    list_display = ('id', 'biller', 'customer', 'amount', 'due_date', 'status')
    list_filter = ('status', 'biller', 'customer')
    search_fields = ('biller__username', 'customer__username', 'description')

@admin.register(Payment)
class PaymentAdmin(admin.ModelAdmin):
    list_display = ('id', 'bill', 'amount', 'payment_date', 'created_by')
    list_filter = ('bill', 'created_by')
    search_fields = ('bill__id', 'created_by__username')

@admin.register(UserProfile)
class UserProfileAdmin(admin.ModelAdmin):
    list_display = ('user', 'role')
    list_filter = ('role',)
    search_fields = ('user__username',)