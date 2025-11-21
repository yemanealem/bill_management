from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib.auth import login, authenticate
from django.contrib.auth.forms import AuthenticationForm
from django.db.models import Sum
from .models import Bill, Payment, UserProfile
from .forms import BillForm
from django.contrib import messages
from django.utils import timezone
from decimal import Decimal


def login_view(request):
    if request.method == 'POST':
        form = AuthenticationForm(request, data=request.POST)
        if form.is_valid():
            username = form.cleaned_data.get('username')
            password = form.cleaned_data.get('password')
            user = authenticate(username=username, password=password)
            if user is not None:
                login(request, user)
                return redirect('bill_list')
    else:
        form = AuthenticationForm()
    return render(request, 'login.html', {'form': form})


@login_required
def bill_list(request):
    # Get or create UserProfile for the user
    user_profile, created = UserProfile.objects.get_or_create(
        user=request.user,
        defaults={'role': 'customer'}  # Default role if profile is created
    )

    # Filter bills based on role
    if user_profile.role == 'admin':
        bills = Bill.objects.all()
    elif user_profile.role == 'biller':
        bills = Bill.objects.filter(biller=request.user)
    else:  # customer or other roles
        bills = Bill.objects.filter(customer=request.user)

    # Update overdue status
    for bill in bills:
        if bill.is_overdue():
            bill.status = 'overdue'
            bill.save()

    return render(request, 'bill_list.html', {'bills': bills})

@login_required
def bill_create(request):
    user_profile = UserProfile.objects.get(user=request.user)
    if user_profile.role not in ['admin', 'biller']:
        messages.error(request, "You are not authorized to create bills.")
        return redirect('bill_list')
    
    if request.method == 'POST':
        form = BillForm(request.POST)
        if form.is_valid():
            bill = form.save(commit=False)
            bill.biller = request.user
            bill.save()
            messages.success(request, "Bill created successfully.")
            return redirect('bill_list')
    else:
        form = BillForm()
    return render(request, 'bill_create.html', {'form': form})

# @login_required
# def bill_detail(request, bill_id):
#     bill = get_object_or_404(Bill, id=bill_id)
#     if request.method == 'POST' and request.user == bill.customer:
#         amount = float(request.POST.get('amount', 0))
#         if amount > 0:
#             Payment.objects.create(bill=bill, amount=amount, created_by=request.user)
#             bill.amount -= amount
#             if bill.amount <= 0:
#                 bill.status = 'paid'
#             bill.save()
#             messages.success(request, "Payment recorded successfully.")
#             return redirect('bill_detail', bill_id=bill.id)
#     return render(request, 'bill_detail.html', {'bill': bill})
@login_required
def bill_detail(request, bill_id):
    bill = get_object_or_404(Bill, id=bill_id)
    if request.method == 'POST' and request.user == bill.customer:
        amount_str = request.POST.get('amount', '0')
        try:
            amount = Decimal(amount_str)
        except Exception:
            messages.error(request, "Invalid amount.")
            return redirect('bill_detail', bill_id=bill.id)
        if amount > 0:
            Payment.objects.create(bill=bill, amount=amount, created_by=request.user)
            bill.amount -= amount
            if bill.amount <= 0:
                bill.status = 'paid'
            bill.save()
            messages.success(request, "Payment recorded successfully.")
            return redirect('bill_detail', bill_id=bill.id)
    return render(request, 'bill_detail.html', {'bill': bill})

@login_required
def dashboard(request):
    user_profile = UserProfile.objects.get(user=request.user)
    if user_profile.role == 'admin':
        total_bills = Bill.objects.count()
        total_paid = Bill.objects.filter(status='paid').aggregate(Sum('amount'))['amount__sum'] or 0
        total_overdue = Bill.objects.filter(status='overdue').aggregate(Sum('amount'))['amount__sum'] or 0
    else:
        total_bills = Bill.objects.filter(customer=request.user).count()
        total_paid = Bill.objects.filter(customer=request.user, status='paid').aggregate(Sum('amount'))['amount__sum'] or 0
        total_overdue = Bill.objects.filter(customer=request.user, status='overdue').aggregate(Sum('amount'))['amount__sum'] or 0
    
    context = {
        'total_bills': total_bills,
        'total_paid': total_paid,
        'total_overdue': total_overdue,
    }
    return render(request, 'bill_dashboard.html', context)