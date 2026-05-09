import os
import sys
from decouple import config
import django
import pymysql

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
sys.path.append(BASE_DIR)
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'ecommerce.settings')
django.setup()

from django.db import transaction
from apps.users.models import User
from apps.products.models import Category, Product
from apps.cart.models import CartItem
from apps.orders.models import Order, OrderItem
from apps.reviews.models import Review

OLD_MYSQL_HOST = config('OLD_MYSQL_HOST', default='127.0.0.1')
OLD_MYSQL_PORT = config('OLD_MYSQL_PORT', default=3306, cast=int)
OLD_MYSQL_DB = config('OLD_MYSQL_DB', default='shopsphere_db')
OLD_MYSQL_USER = config('OLD_MYSQL_USER', default='root')
OLD_MYSQL_PASSWORD = config('OLD_MYSQL_PASSWORD', default='')


def get_connection():
    return pymysql.connect(
        host=OLD_MYSQL_HOST,
        port=OLD_MYSQL_PORT,
        user=OLD_MYSQL_USER,
        password=OLD_MYSQL_PASSWORD,
        database=OLD_MYSQL_DB,
        charset='utf8mb4',
        cursorclass=pymysql.cursors.DictCursor,
    )


def column_exists(cursor, table, column_name):
    cursor.execute('SHOW COLUMNS FROM `{}` LIKE %s'.format(table), (column_name,))
    return cursor.fetchone() is not None


def get_default_vendor():
    vendor, _ = User.objects.get_or_create(
        email='vendor@shopsphere.local',
        defaults={
            'username': 'vendor@shopsphere.local',
            'name': 'Default Vendor',
            'role': User.ROLE_VENDOR,
            'is_active': True,
        }
    )
    return vendor


def load_users(cursor):
    cursor.execute('SELECT id, name, email, password, created_at, address FROM users')
    for row in cursor.fetchall():
        User.objects.update_or_create(
            pk=row['id'],
            defaults={
                'username': row['email'],
                'name': row['name'] or row['email'],
                'email': row['email'],
                'password': row['password'],
                'address': row.get('address') or '',
                'role': User.ROLE_CUSTOMER,
                'is_active': True,
                'created_at': row.get('created_at'),
            },
        )
    if column_exists(cursor, 'admins', 'id'):
        cursor.execute('SELECT id, name, email, password, created_at FROM admins')
        for row in cursor.fetchall():
            User.objects.update_or_create(
                pk=row['id'],
                defaults={
                    'username': row['email'],
                    'name': row['name'],
                    'email': row['email'],
                    'password': row['password'],
                    'role': User.ROLE_ADMIN,
                    'is_active': True,
                    'created_at': row.get('created_at'),
                },
            )


def load_categories(cursor):
    cursor.execute('SELECT id, name, slug, description, created_at FROM categories')
    for row in cursor.fetchall():
        Category.objects.update_or_create(
            pk=row['id'],
            defaults={
                'name': row['name'],
                'slug': row['slug'],
                'description': row.get('description') or '',
                'created_at': row.get('created_at'),
            },
        )


def load_products(cursor):
    has_vendor = column_exists(cursor, 'products', 'vendor_id')
    default_vendor = get_default_vendor()
    cursor.execute('SELECT * FROM products')
    for row in cursor.fetchall():
        vendor = default_vendor
        if has_vendor and row.get('vendor_id'):
            vendor = User.objects.filter(pk=row['vendor_id']).first() or default_vendor
        category = Category.objects.filter(pk=row['category_id']).first()
        if not category:
            continue
        Product.objects.update_or_create(
            pk=row['id'],
            defaults={
                'vendor': vendor,
                'category': category,
                'name': row['name'],
                'slug': row['slug'] or row['name'].replace(' ', '-').lower(),
                'description': row.get('description') or '',
                'price': row.get('price') or 0,
                'stock': row.get('stock') or 0,
                'image': row.get('image') or '',
                'image_alt': row.get('image_alt') or row['name'],
                'rating_avg': row.get('rating_avg') or 0,
                'rating_count': row.get('rating_count') or 0,
                'is_active': bool(row.get('is_active', 1)),
                'created_at': row.get('created_at'),
            },
        )


def load_cart(cursor):
    cursor.execute('SELECT id, user_id, product_id, quantity, created_at FROM cart')
    for row in cursor.fetchall():
        user = User.objects.filter(pk=row['user_id']).first()
        product = Product.objects.filter(pk=row['product_id']).first()
        if not user or not product:
            continue
        CartItem.objects.update_or_create(
            pk=row['id'],
            defaults={
                'user': user,
                'product': product,
                'quantity': row.get('quantity', 1),
                'created_at': row.get('created_at'),
            },
        )


def load_orders(cursor):
    cursor.execute('SELECT * FROM orders')
    for row in cursor.fetchall():
        user = User.objects.filter(pk=row['user_id']).first()
        if not user:
            continue
        Order.objects.update_or_create(
            pk=row['id'],
            defaults={
                'order_number': row.get('tracking_code') or f'ORD-{row["id"]:06d}',
                'customer': user,
                'customer_name': row.get('customer_name') or user.name,
                'customer_email': row.get('customer_email') or user.email,
                'customer_phone': row.get('customer_phone') or '',
                'shipping_address': row.get('shipping_address') or '',
                'total': row.get('total') or 0,
                'status': row.get('status') or Order.STATUS_PENDING,
                'payment_method': row.get('payment_method') or 'Card',
                'payment_reference': row.get('payment_reference') or '',
                'created_at': row.get('created_at'),
            },
        )


def load_order_items(cursor):
    cursor.execute('SELECT * FROM order_items')
    for row in cursor.fetchall():
        order = Order.objects.filter(pk=row['order_id']).first()
        product = Product.objects.filter(pk=row['product_id']).first()
        if not order or not product:
            continue
        OrderItem.objects.update_or_create(
            pk=row['id'],
            defaults={
                'order': order,
                'product': product,
                'quantity': row.get('quantity', 1),
                'price': row.get('price') or 0,
                'status': order.status,
            },
        )


def load_reviews(cursor):
    if column_exists(cursor, 'ratings', 'id'):
        cursor.execute('SELECT * FROM ratings')
        for row in cursor.fetchall():
            product = Product.objects.filter(pk=row['product_id']).first()
            user = User.objects.filter(pk=row['user_id']).first()
            if not product or not user:
                continue
            Review.objects.update_or_create(
                pk=row['id'],
                defaults={
                    'product': product,
                    'customer': user,
                    'rating': row.get('rating') or 0,
                    'comment': row.get('review') or '',
                    'created_at': row.get('created_at'),
                },
            )
    elif column_exists(cursor, 'reviews', 'id'):
        cursor.execute('SELECT * FROM reviews')
        for row in cursor.fetchall():
            product = Product.objects.filter(pk=row['product_id']).first()
            user = User.objects.filter(pk=row['customer_id']).first()
            if not product or not user:
                continue
            Review.objects.update_or_create(
                pk=row['id'],
                defaults={
                    'product': product,
                    'customer': user,
                    'rating': row.get('rating') or 0,
                    'comment': row.get('comment') or '',
                    'created_at': row.get('created_at'),
                },
            )


def main():
    with get_connection() as connection:
        cursor = connection.cursor()
        with transaction.atomic():
            print('Importing users...')
            load_users(cursor)
            print('Importing categories...')
            load_categories(cursor)
            print('Importing products...')
            load_products(cursor)
            print('Importing cart items...')
            load_cart(cursor)
            print('Importing orders...')
            load_orders(cursor)
            print('Importing order items...')
            load_order_items(cursor)
            print('Importing reviews...')
            load_reviews(cursor)
    print('Data migration finished successfully.')


if __name__ == '__main__':
    main()
