from django import forms
from apps.orders.models import Order


class CheckoutShippingForm(forms.ModelForm):
    class Meta:
        model = Order
        fields = ['customer_name', 'customer_email', 'customer_phone', 'shipping_address', 'payment_method']
        widgets = {
            'shipping_address': forms.Textarea(attrs={'rows': 3}),
            'payment_method': forms.Select(choices=[('Card', 'Card'), ('Cash', 'Cash on Delivery')]),
        }
