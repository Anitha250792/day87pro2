from django import forms
from .models import Product

class OrderForm(forms.Form):
    customer_name = forms.CharField(max_length=200)
    customer_email = forms.EmailField()
    address = forms.CharField(widget=forms.Textarea(attrs={'rows':3}))
    product = forms.ModelChoiceField(queryset=Product.objects.all())
    quantity = forms.IntegerField(min_value=1, initial=1)

class ContactForm(forms.Form):
    name = forms.CharField(max_length=200)
    email = forms.EmailField()
    subject = forms.CharField(max_length=200)
    message = forms.CharField(widget=forms.Textarea(attrs={'rows':4}))
