from django.contrib.auth.decorators import login_required
from django.http import JsonResponse
from django.shortcuts import get_object_or_404, redirect, render
from apps.cart.models import CartItem
from apps.cart.utils import add_to_cart, get_cart_item_count, get_session_cart
from apps.products.models import Product


def cart_view(request):
    """Render the cart page for guests and logged-in users."""
    items = []
    if request.user.is_authenticated:
        db_items = CartItem.objects.filter(user=request.user).select_related('product')
        for item in db_items:
            product = item.product
            price = product.price
            quantity = item.quantity
            items.append({
                'product_id': product.id,
                'name': product.name,
                'image_url': product.image.url if product.image else '',
                'price': price,
                'quantity': quantity,
                'subtotal': price * quantity,
                'stock': product.stock,
            })
    else:
        session_items = get_session_cart(request)
        for item in session_items:
            product = Product.objects.filter(pk=item['product_id'], is_active=True).first()
            if product:
                price = product.price
                quantity = item['quantity']
                items.append({
                    'product_id': product.id,
                    'name': product.name,
                    'image_url': product.image.url if product.image else '',
                    'price': price,
                    'quantity': quantity,
                    'subtotal': price * quantity,
                    'stock': product.stock,
                })
    total = sum(item['subtotal'] for item in items)
    shipping = 0 if total >= 100 else 12.00 if items else 0
    grand_total = total + shipping
    return render(request, 'cart/cart.html', {
        'items': items,
        'total': total,
        'shipping': shipping,
        'grand_total': grand_total,
    })


def cart_add_api(request):
    """API endpoint to add a product to the cart."""
    if request.method != 'POST':
        return JsonResponse({'error': 'Invalid method.'}, status=405)
    product_id = request.POST.get('product_id')
    quantity = int(request.POST.get('quantity', 1))
    if not product_id:
        return JsonResponse({'error': 'Product id required.'}, status=400)
    try:
        product = get_object_or_404(Product, pk=product_id)
    except Exception:
        return JsonResponse({'error': 'Product not found.'}, status=404)
    add_to_cart(request, product.id, quantity)
    return JsonResponse({'message': 'Added to cart', 'cart_count': get_cart_item_count(request)})


def cart_update_api(request):
    """Update quantity or remove item from cart."""
    if request.method != 'POST':
        return JsonResponse({'error': 'Invalid method.'}, status=405)
    product_id = request.POST.get('product_id')
    if not product_id:
        return JsonResponse({'error': 'Product id required.'}, status=400)
    quantity = int(request.POST.get('quantity', 1))
    if request.user.is_authenticated:
        item = get_object_or_404(CartItem, user=request.user, product_id=product_id)
        if quantity <= 0:
            item.delete()
            return JsonResponse({'message': 'Removed from cart', 'cart_count': get_cart_item_count(request)})
        item.quantity = quantity
        item.save()
        return JsonResponse({'message': 'Cart updated', 'cart_count': get_cart_item_count(request)})
    session = get_session_cart(request)
    updated = False
    for item in session:
        if item['product_id'] == int(product_id):
            if quantity <= 0:
                session.remove(item)
            else:
                item['quantity'] = quantity
            updated = True
            break
    request.session['cart'] = session
    if not updated:
        return JsonResponse({'error': 'Item not found.'}, status=404)
    return JsonResponse({'message': 'Cart updated', 'cart_count': get_cart_item_count(request)})


def cart_remove_api(request):
    """Remove a product from the cart."""
    if request.method != 'POST':
        return JsonResponse({'error': 'Invalid method.'}, status=405)
    product_id = request.POST.get('product_id')
    if not product_id:
        return JsonResponse({'error': 'Product id required.'}, status=400)
    if request.user.is_authenticated:
        CartItem.objects.filter(user=request.user, product_id=product_id).delete()
    else:
        session = get_session_cart(request)
        session = [item for item in session if item['product_id'] != int(product_id)]
        request.session['cart'] = session
    return JsonResponse({'message': 'Item removed', 'cart_count': get_cart_item_count(request)})
