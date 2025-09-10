from django.db import models
from django.contrib.auth.models import User
from django.db.models.signals import post_save
from django.dispatch import receiver
from app.sendmail import send_stock_notification_email


class Type(models.Model):
    name = models.CharField(max_length=50)

    def __str__(self):
        return self.name


class Color(models.Model):
    name = models.CharField(max_length=50)

    def __str__(self):
        return self.name


class Category(models.Model):
    name = models.CharField(max_length=100)

    def __str__(self):
        return self.name

class Gift(models.Model):
    name = models.CharField(max_length=50)

    def __str__(self):
        return self.name
    
class Product(models.Model):
    type_obj = models.ForeignKey(Type, on_delete=models.CASCADE, related_name='type_obj')
    category_obj = models.ForeignKey(Category, on_delete=models.CASCADE, related_name='category_obj')
    Color_obj = models.ManyToManyField(Color, related_name='color_obj')
    wear_select=[
        ('Daily', 'Daily'),
        ('Party', 'Party')
    ]
    wear = models.CharField(max_length=10, choices=wear_select, default='Daily')
    gift_obj=models.ManyToManyField(Gift, related_name='gift_to_obj')

    name = models.CharField(max_length=200)
    description = models.TextField()

    price = models.DecimalField(max_digits=10, decimal_places=2)
    discount_price = models.DecimalField(max_digits=10, decimal_places=2)

    image = models.ImageField(upload_to='products/')
    image2 = models.ImageField(upload_to='products/', blank=True, null=True)
    image3 = models.ImageField(upload_to='products/', blank=True, null=True)
    image4 = models.ImageField(upload_to='products/', blank=True, null=True)
    image5 = models.ImageField(upload_to='products/', blank=True, null=True)

    stock = models.PositiveIntegerField()
    is_available = models.BooleanField(default=True)

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return self.name

    def save(self, *args, **kwargs):
        request = kwargs.pop('request', None)  # Get request object if provided
        
        if self.pk:
            old_stock = Product.objects.get(pk=self.pk).stock
            if old_stock == 0 and self.stock > 0:
                notifications = StockNotification.objects.filter(
                    product=self,
                    is_notified=False
                )
                for notification in notifications:
                    if send_stock_notification_email(notification.user, self, request):
                        notification.is_notified = True
                        notification.save()

        super().save(*args, **kwargs)

class Cart(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='cart')

    def __str__(self):
        return f"Cart of {self.user.username}"



from decimal import Decimal

class CartItem(models.Model):
    cart = models.ForeignKey(Cart, on_delete=models.CASCADE, related_name='items')
    product = models.ForeignKey(Product, on_delete=models.CASCADE)
    quantity = models.PositiveIntegerField(default=1)
    added_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ('cart', 'product')

    def __str__(self):
        return f"{self.quantity} x {self.product.name}"

    def total_price(self):
        return self.quantity * self.product.price

    def discounted_total(self):
        return self.quantity * self.product.discount_price
    

    def saved_amount(self):
        return (Decimal(self.product.price) - Decimal(self.product.discount_price)) * self.quantity



class Wishlist(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='wishlist_items')
    product = models.ForeignKey(Product, on_delete=models.CASCADE, related_name='wishlisted_by')
    added_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ('user', 'product')
        ordering = ['-added_at']

    def __str__(self):
        return f"{self.user.username} - {self.product.name}"


class OrderItem(models.Model):
    """Separate model for order items to avoid conflicts with cart items"""
    order = models.ForeignKey('Order', on_delete=models.CASCADE, related_name='order_items')
    product = models.ForeignKey(Product, on_delete=models.CASCADE)
    quantity = models.PositiveIntegerField(default=1)
    price_at_time = models.DecimalField(max_digits=10, decimal_places=2)  
    discount_price_at_time = models.DecimalField(max_digits=10, decimal_places=2) 

    def __str__(self):
        return f"{self.quantity} x {self.product.name}"

    def total_price(self):
        return self.quantity * self.price_at_time

    def discounted_total(self):
        return self.quantity * self.discount_price_at_time

    def saved_amount(self):
        return (self.price_at_time - self.discount_price_at_time) * self.quantity


class Order(models.Model):
    PAYMENT_STATUS_CHOICES = [
        ('Pending', 'Pending'),
        ('Paid', 'Paid'),
        ('Failed', 'Failed'),
        ('Cancelled', 'Cancelled'),
    ]
    
    ORDER_STATUS_CHOICES = [
        ('Pending', 'Pending'),
        ('Confirmed', 'Confirmed'),
        ('Shipped', 'Shipped'),
        ('Delivered', 'Delivered'),
        ('Cancelled', 'Cancelled'),
    ]
    
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    total_price = models.DecimalField(max_digits=10, decimal_places=2)
    status = models.CharField(max_length=20, choices=ORDER_STATUS_CHOICES, default='Pending')
    payment_status = models.CharField(max_length=20, choices=PAYMENT_STATUS_CHOICES, default='Pending')
    payment_id = models.CharField(max_length=100, blank=True, null=True)
    razorpay_order_id = models.CharField(max_length=100, blank=True, null=True)
    ordered_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"Order #{self.id} - {self.user.username} - {self.payment_status}"
    
    def get_order_items_details(self):
        """Get detailed information about order items"""
        items_details = []
        for item in self.order_items.all():
            items_details.append({
                'product': item.product,
                'quantity': item.quantity,
                'price': item.discount_price_at_time,
                'total': item.discounted_total(),
            })
        return items_details

    shipping_address = models.ForeignKey(
        'Address', 
        on_delete=models.SET_NULL,  # Changed from CASCADE to SET_NULL
        null=True, 
        blank=True
    )
    address_snapshot = models.JSONField(null=True, blank=True)  # Store address data
    notes = models.TextField(blank=True, null=True)  
    
    def save(self, *args, **kwargs):
        # Save address snapshot when order is created
        if self.shipping_address and not self.address_snapshot:
            self.address_snapshot = {
                'full_name': self.shipping_address.full_name,
                'phone': self.shipping_address.phone,
                'street': self.shipping_address.street,
                'city': self.shipping_address.city,
                'state': self.shipping_address.state,
                'landmark': self.shipping_address.landmark,
                'pincode': self.shipping_address.pincode
            }
        super().save(*args, **kwargs)




class Address(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='addresses')
    full_name = models.CharField(max_length=100)
    phone = models.CharField(max_length=15)

    street = models.CharField(max_length=255)
    city = models.CharField(max_length=100)

    state = models.CharField(max_length=100)
    landmark = models.CharField(max_length=100)
    pincode = models.CharField(max_length=10)

    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.full_name}, {self.city}"


@receiver(post_save, sender=User)
def create_cart_for_new_user(sender, instance, created, **kwargs):
    if created:
        Cart.objects.create(user=instance)



class StockNotification(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    product = models.ForeignKey(Product, on_delete=models.CASCADE)
    created_at = models.DateTimeField(auto_now_add=True)
    is_notified = models.BooleanField(default=False)

    class Meta:
        unique_together = ('user', 'product')  

    def __str__(self):
        return f"{self.user.username} - {self.product.name}"

