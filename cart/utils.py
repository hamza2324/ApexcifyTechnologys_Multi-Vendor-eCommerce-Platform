from django.shortcuts import get_object_or_404
from apps.cart.models import CartItem
from apps.products.models import Product


def get_cart_item_count(request):
    if request.user.is_authenticated:
        return CartItem.objects.filter(user=request.user).count()
    return sum(item.get('quantity', 0) for item in request.session.get('cart', []))


def get_session_cart(request):
    return request.session.setdefault('cart', [])


def merge_session_cart(request):
    if not request.user.is_authenticated:
        return
    session_cart = request.session.get('cart', [])
    for item in session_cart:
        try:
            product = Product.objects.get(pk=item.get('product_id'))
        except Product.DoesNotExist:
            continue
        cart_item, created = CartItem.objects.get_or_create(user=request.user, product=product)
        if created:
            cart_item.quantity = item.get('quantity', 1)
        else:
            cart_item.quantity += item.get('quantity', 1)
        cart_item.save()
    request.session['cart'] = []


def add_to_cart(request, product_id, quantity=1):
    product = get_object_or_404(Product, pk=product_id, is_active=True)
    if request.user.is_authenticated:
        cart_item, created = CartItem.objects.get_or_create(user=request.user, product=product)
        cart_item.quantity = max(1, cart_item.quantity + quantity)
        cart_item.save()
        return cart_item
    session_cart = get_session_cart(request)
    for item in session_cart:
        if item['product_id'] == product.id:
            item['quantity'] += quantity
            break
    else:
        session_cart.append({'product_id': product.id, 'quantity': quantity})
    request.session['cart'] = session_cart
    return None
