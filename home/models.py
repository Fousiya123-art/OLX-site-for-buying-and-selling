from django.db import models
from django.contrib.auth.models import User

class category(models.Model):
    name = models.CharField(max_length=50)
    imgc = models.ImageField(upload_to='category', null=True, blank=True)

    def __str__(self):
        return self.name
    
class profile(models.Model):
    imgp = models.ImageField(upload_to='profile')
    phone = models.CharField(max_length=15)
    us = models.OneToOneField(User, on_delete=models.CASCADE)

    def __str__(self):
        return str(self.us)
    
class product(models.Model):
    name = models.CharField(max_length=50)
    price = models.FloatField()
    description = models.TextField(null=True, blank=True)
    img1 = models.ImageField(upload_to='product')
    cat = models.ForeignKey(category, on_delete=models.CASCADE)
    us = models.ForeignKey(User, on_delete=models.CASCADE, default=1)

    def __str__(self):
        return self.name
    
class cart(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    product = models.ForeignKey(product, on_delete=models.CASCADE)
    quantity = models.PositiveIntegerField(default=1)
    added_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.user.username} - {self.product.name}"

class Order(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    product = models.ForeignKey(product, on_delete=models.CASCADE)
    quantity = models.PositiveIntegerField()
    price = models.FloatField()
    status = models.CharField(
        max_length=20,
        default='Placed'
    )
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Order {self.id} - {self.product.name}"




