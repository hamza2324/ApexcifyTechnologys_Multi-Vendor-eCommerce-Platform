from django.contrib import messages
from django.contrib.auth.decorators import login_required, user_passes_test
from django.db.models import Sum
from django.shortcuts import get_object_or_404, redirect, render
from apps.products.forms import CategoryForm
from apps.products.models import Category, Product
from apps.reviews.models import Review
from apps.orders.models import Order
from apps.users.models import User


def admin_required(user):
    return user.is_authenticated and user.role == user.ROLE_ADMIN


@login_required
@user_passes_test(admin_required)
def dashboard_home(request):
    """Render admin overview statistics."""
    total_users = User.objects.count()
    total_products = Product.objects.count()
    total_orders = Order.objects.count()
    revenue = Order.objects.aggregate(total=Sum('total'))['total'] or 0
    return render(request, 'admin_panel/dashboard.html', {
        'total_users': total_users,
        'total_products': total_products,
        'total_orders': total_orders,
        'revenue': revenue,
    })


@login_required
@user_passes_test(admin_required)
def manage_users(request):
    """Allow admin to manage users and change roles."""
    users = User.objects.exclude(pk=request.user.pk)
    if request.method == 'POST':
        user_id = request.POST.get('user_id')
        action = request.POST.get('action')
        user = get_object_or_404(User, pk=user_id)
        if action == 'activate':
            user.is_active = True
        elif action == 'deactivate':
            user.is_active = False
        elif action in [User.ROLE_ADMIN, User.ROLE_VENDOR, User.ROLE_CUSTOMER]:
            user.role = action
        user.save()
        messages.success(request, 'User updated successfully.')
        return redirect('dashboard:users')
    return render(request, 'admin_panel/users.html', {'users': users})


@login_required
@user_passes_test(admin_required)
def manage_products(request):
    """Allow admin to approve or reject vendor product listings."""
    products = Product.objects.select_related('vendor', 'category').all()
    if request.method == 'POST':
        product_id = request.POST.get('product_id')
        action = request.POST.get('action')
        product = get_object_or_404(Product, pk=product_id)
        if action == 'approve':
            product.is_active = True
        elif action == 'reject':
            product.is_active = False
        product.save()
        messages.success(request, 'Product visibility updated.')
        return redirect('dashboard:products')
    return render(request, 'admin_panel/products.html', {'products': products})


@login_required
@user_passes_test(admin_required)
def manage_orders(request):
    """Allow admin to view and update overall order statuses."""
    orders = Order.objects.order_by('-created_at')
    if request.method == 'POST':
        order_id = request.POST.get('order_id')
        status = request.POST.get('status')
        order = get_object_or_404(Order, pk=order_id)
        if status in dict(Order.STATUS_CHOICES):
            order.status = status
            order.save()
            messages.success(request, 'Order status updated.')
        return redirect('dashboard:orders')
    return render(request, 'admin_panel/orders.html', {'orders': orders})


@login_required
@user_passes_test(admin_required)
def manage_categories(request):
    """Allow admin to manage product categories."""
    categories = Category.objects.all()
    form = CategoryForm(request.POST or None)
    if request.method == 'POST' and form.is_valid():
        form.save()
        messages.success(request, 'Category saved.')
        return redirect('dashboard:categories')
    return render(request, 'admin_panel/categories.html', {'categories': categories, 'form': form})


@login_required
@user_passes_test(admin_required)
def manage_reviews(request):
    """Allow admin to view and delete any review."""
    reviews = Review.objects.select_related('product', 'customer').all()
    if request.method == 'POST':
        review_id = request.POST.get('review_id')
        review = get_object_or_404(Review, pk=review_id)
        review.delete()
        messages.success(request, 'Review removed.')
        return redirect('dashboard:reviews')
    return render(request, 'admin_panel/reviews.html', {'reviews': reviews})
