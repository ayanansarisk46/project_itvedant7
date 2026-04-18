from django.shortcuts import render
from django.contrib.admin.views.decorators import staff_member_required
from django.db.models import Sum, Count
from django.db.models.functions import TruncDay, TruncWeek, TruncMonth
from django.utils import timezone
from datetime import timedelta
import csv
from django.http import HttpResponse

from .models import Order, OrderItem, Artwork, Category
from django.contrib.auth.models import User

@staff_member_required
def dashboard_home(request):
    # Base Querysets
    orders_qs = Order.objects.all()
    users_qs = User.objects.all()

    # Filtering
    date_filter = request.GET.get('date_filter', 'all')
    now = timezone.now()
    if date_filter == '7days':
        orders_qs = orders_qs.filter(created_at__gte=now - timedelta(days=7))
        users_qs = users_qs.filter(date_joined__gte=now - timedelta(days=7))
    elif date_filter == 'month':
        orders_qs = orders_qs.filter(created_at__gte=now - timedelta(days=30))
        users_qs = users_qs.filter(date_joined__gte=now - timedelta(days=30))
    elif date_filter == 'custom':
        start_date = request.GET.get('start_date')
        end_date = request.GET.get('end_date')
        if start_date and end_date:
            orders_qs = orders_qs.filter(created_at__range=[start_date, end_date])
            users_qs = users_qs.filter(date_joined__range=[start_date, end_date])

    # category_filter = request.GET.get('category_filter', '')
    # region_filter = request.GET.get('region_filter', '')
    # if region_filter:
    #     orders_qs = orders_qs.filter(region=region_filter)

    # 1. Summary Tiles / KPIs
    total_sales = orders_qs.count()
    total_revenue = orders_qs.aggregate(Sum('total_amount'))['total_amount__sum'] or 0
    total_users = users_qs.count()
    artworks_listed = Artwork.objects.count()

    # 2. View Charts & Trends (Prepared Data for Charts)
    # Revenue over time (daily for this example)
    revenue_trend = orders_qs.annotate(date=TruncDay('created_at')).values('date').annotate(revenue=Sum('total_amount')).order_by('date')
    dates = [item['date'].strftime('%Y-%m-%d') for item in revenue_trend]
    revenues = [float(item['revenue']) for item in revenue_trend]

    # Pie chart of artwork categories sold
    category_sales = OrderItem.objects.filter(order__in=orders_qs).values('artwork__category__name').annotate(total=Sum('quantity'))
    cat_names = [item['artwork__category__name'] for item in category_sales]
    cat_totals = [item['total'] for item in category_sales]

    # Table of top 5 best-selling artworks
    top_artworks = OrderItem.objects.filter(order__in=orders_qs).values('artwork__title').annotate(sold=Sum('quantity')).order_by('-sold')[:5]

    # New user registration trend
    user_trend = users_qs.annotate(date=TruncDay('date_joined')).values('date').annotate(count=Count('id')).order_by('date')
    user_dates = [item['date'].strftime('%Y-%m-%d') for item in user_trend]
    user_counts = [item['count'] for item in user_trend]
    
    categories = Category.objects.all()
    regions = Order.objects.values_list('region', flat=True).distinct()

    context = {
        'total_sales': total_sales,
        'total_revenue': total_revenue,
        'total_users': total_users,
        'artworks_listed': artworks_listed,
        
        'dates': dates,
        'revenues': revenues,
        'cat_names': cat_names,
        'cat_totals': cat_totals,
        'user_dates': user_dates,
        'user_counts': user_counts,
        
        'top_artworks': top_artworks,
        'categories': categories,
        'regions': regions,
        'date_filter': date_filter,
    }
    return render(request, 'dashboard/index.html', context)


@staff_member_required
def export_csv(request):
    response = HttpResponse(content_type='text/csv')
    response['Content-Disposition'] = 'attachment; filename="dashboard_export.csv"'
    writer = csv.writer(response)
    
    writer.writerow(['Order ID', 'User', 'Total Amount', 'Region', 'Date'])
    
    # Simple export of all orders
    orders = Order.objects.all().order_by('-created_at')
    for doc in orders:
        writer.writerow([doc.id, doc.user.username, doc.total_amount, doc.region, doc.created_at])
        
    return response

