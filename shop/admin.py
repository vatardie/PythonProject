from django.contrib import admin

from .models import ContactMessage, Product


@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    list_display = ("name", "pet", "weight", "price", "badge", "is_hit", "is_new", "featured_order")
    list_filter = ("pet", "age", "ingredient", "is_hit", "is_new")
    list_editable = ("featured_order",)
    search_fields = ("name", "flavor", "subtitle")
    prepopulated_fields = {"slug": ("name",)}


@admin.register(ContactMessage)
class ContactMessageAdmin(admin.ModelAdmin):
    list_display = ("name", "email", "subject", "created_at", "is_processed")
    list_filter = ("is_processed", "subject")
    search_fields = ("name", "email", "message")
    readonly_fields = ("created_at",)
