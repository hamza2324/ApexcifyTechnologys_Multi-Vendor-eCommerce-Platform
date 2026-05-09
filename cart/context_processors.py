from apps.cart.utils import get_cart_item_count


def cart_item_count(request):
    return {'cart_item_count': get_cart_item_count(request)}
