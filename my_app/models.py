from django.conf import settings
from django.db import models
from django.contrib.auth.models import User
from django.db import models
from django.contrib.auth import get_user_model
from django.utils.text import slugify
from django.db import models
from django.db.models import F, Sum


User = get_user_model()

class Category(models.Model):
    name = models.CharField(max_length=50, unique=True)
    icon = models.CharField(max_length=50, blank=True)  # For Bootstrap icons

    def __str__(self):
        return self.name

class ScrapItem(models.Model):
    CATEGORY_CHOICES = [
        ('all', 'All'),
        ('paper', 'Paper'),
        ('plastic', 'Plastic'),
        ('metal', 'Metal'),
        ('e-waste', 'E-Waste'),
        ('glass', 'Glass'),
    ]

    name = models.CharField(max_length=100)
    price = models.DecimalField(max_digits=10, decimal_places=2)
    price_unit = models.CharField(max_length=20, choices=[
        ('per kg', 'per kg'),
        ('per pcs', 'per piece')
    ])
    category = models.ForeignKey(Category, on_delete=models.CASCADE)
    image = models.ImageField(upload_to='scrap_items/')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    is_active = models.BooleanField(default=True)

    def __str__(self):
        return f"{self.name} ({self.get_price_display()})"

    def get_price_display(self):
        return f"₹{self.price} {self.price_unit}"

    slug = models.SlugField(max_length=255, unique=True, blank=True)

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.name)
        super().save(*args, **kwargs)

class Cart(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    items = models.ManyToManyField(ScrapItem, through='CartItem')

    created_at = models.DateTimeField(auto_now_add=True)

    def total_items(self):
        return self.items.count()
    def total_price(self):
        return self.items.aggregate(
            total=Sum(F('quantity') * F('scrap_item__price'))
        )['total'] or 0



class CartItem(models.Model):
    cart = models.ForeignKey(Cart, related_name='cart_items', on_delete=models.CASCADE)
    scrap_item = models.ForeignKey(ScrapItem, on_delete=models.CASCADE)
    quantity = models.PositiveIntegerField(default=1)

    class Meta:
        unique_together = ('cart', 'scrap_item')



from django.db import models
from django.contrib.auth.models import User

class ScrapPickupRequest(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    image = models.ImageField(upload_to='scrap_images/')
    note = models.TextField(blank=True, null=True)
    address = models.TextField()
    day = models.TextField()  # Optional: could be auto-set from pickup_date
    pickup_date = models.DateField()
    pickup_time_slot = models.CharField(max_length=50)
    is_reviewed = models.BooleanField(default=False)
    uploaded_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.user.username}'s Scrap Request on {self.pickup_date}"
