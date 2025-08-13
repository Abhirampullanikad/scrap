from django.contrib import admin
from django.utils.html import format_html

from .models import Category, ScrapItem


class ScrapItemAdmin(admin.ModelAdmin):
    list_display = ('name', 'category', 'price', 'price_unit', 'is_active')
    list_filter = ('category', 'is_active', 'created_at')
    search_fields = ('name', 'description')
    prepopulated_fields = {'slug': ('name',)}
    readonly_fields = ('created_at', 'updated_at')

admin.site.register(Category)
admin.site.register(ScrapItem, ScrapItemAdmin)


from django.contrib import admin
from .models import ScrapPickupRequest

@admin.register(ScrapPickupRequest)
class ScrapPickupAdmin(admin.ModelAdmin):
    list_display = ('user', 'pickup_date', 'pickup_time_slot', 'address', 'uploaded_at', 'is_reviewed')
    list_filter = ('pickup_date', 'pickup_time_slot', 'is_reviewed')
    search_fields = ('user__username', 'user__email', 'address', 'note')