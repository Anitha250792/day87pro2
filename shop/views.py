from django.shortcuts import render, redirect, get_object_or_404
from django.urls import reverse
from django.conf import settings
from django.http import JsonResponse
from django.template.loader import render_to_string
from django.core.mail import send_mail
from .forms import OrderForm, ContactForm
from .models import Product, Order, OrderItem
from decimal import Decimal

def product_list(request):
    products = Product.objects.all()
    return render(request, 'shop/product_list.html', {'products': products})

def order_create(request):
    if request.method == 'POST':
        form = OrderForm(request.POST)
        if form.is_valid():
            # create order
            order = Order.objects.create(
                customer_name=form.cleaned_data['customer_name'],
                customer_email=form.cleaned_data['customer_email'],
                address=form.cleaned_data['address'],
            )
            product = form.cleaned_data['product']
            quantity = int(form.cleaned_data['quantity'])
            item = OrderItem.objects.create(
                order=order,
                product=product,
                quantity=quantity,
                unit_price=product.price
            )
            # compute total
            total = Decimal('0.00')
            for it in order.items.all():
                total += it.line_total
            order.total_amount = total
            order.save()

            # send confirmation email to customer
            subject = f"Order Confirmation - Order #{order.pk}"
            plain_message = render_to_string('shop/email/order_confirmation.txt', {'order': order})
            html_message = render_to_string('shop/email/order_confirmation.html', {'order': order})
            send_mail(
                subject=subject,
                message=plain_message,
                from_email=settings.DEFAULT_FROM_EMAIL,
                recipient_list=[order.customer_email],
                fail_silently=False,
                html_message=html_message
            )

            # redirect to success page
            return redirect(reverse('shop:order_success', kwargs={'order_id': order.pk}))
    else:
        form = OrderForm()
    return render(request, 'shop/order_form.html', {'form': form})

def order_success(request, order_id):
    order = get_object_or_404(Order, pk=order_id)
    return render(request, 'shop/order_success.html', {'order': order})

def contact_view(request):
    if request.method == 'POST':
        form = ContactForm(request.POST)
        if form.is_valid():
            subject = f"Customer Query: {form.cleaned_data['subject']}"
            message = (
                f"From: {form.cleaned_data['name']} <{form.cleaned_data['email']}>\n\n"
                f"{form.cleaned_data['message']}"
            )
            admin_emails = [email for _, email in settings.ADMINS]
            if not admin_emails:
                admin_emails = ['admin@example.com']  # fallback
            send_mail(
                subject=subject,
                message=message,
                from_email=settings.DEFAULT_FROM_EMAIL,
                recipient_list=admin_emails,
                fail_silently=False
            )
            return render(request, 'shop/contact.html', {'form': ContactForm(), 'sent': True})
    else:
        form = ContactForm()
    return render(request, 'shop/contact.html', {'form': form})

# JSON endpoint for order details
def api_order_detail(request, order_id):
    order = get_object_or_404(Order, pk=order_id)
    items = []
    for it in order.items.all():
        items.append({
            'product': it.product.name,
            'quantity': it.quantity,
            'unit_price': str(it.unit_price),
            'line_total': str(it.line_total),
        })
    data = {
        'order_id': order.pk,
        'customer_name': order.customer_name,
        'customer_email': order.customer_email,
        'address': order.address,
        'total_amount': str(order.total_amount),
        'created_at': order.created_at.isoformat(),
        'items': items,
    }
    return JsonResponse(data)
