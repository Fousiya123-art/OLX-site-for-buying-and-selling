from django import forms
from .models import *


class productForm(forms.ModelForm):
    class Meta:
        model = product
        exclude = ['us']
        # fields = ['name', 'description', 'price', 'category']


class editproductForm(forms.ModelForm):
    class Meta:
        model = product
        exclude = ['us']
        # fields = ['name', 'description', 'price', 'cat']


class profileForm(forms.ModelForm):
    class Meta:
        model = profile
        exclude = ['us']

        