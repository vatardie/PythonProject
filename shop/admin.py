from django.contrib import admin
from django.templatetags.static import static
from django.utils.html import format_html

from .models import Order, OrderItem, Product

admin.site.site_header = "ХВОСТ. — управление магазином"
admin.site.site_title = "ХВОСТ. админка"
admin.site.index_title = "Магазин"


@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    list_display = (
        "preview",
        "name",
        "pet",
        "weight",
        "price",
        "badge",
        "is_hit",
        "is_new",
        "featured_order",
    )
    list_display_links = ("name",)
    list_editable = ("price", "featured_order")
    list_filter = ("pet", "age", "ingredient", "is_hit", "is_new")
    search_fields = ("name", "subtitle", "description")
    prepopulated_fields = {"slug": ("name",)}
    save_on_top = True
    list_per_page = 30
    readonly_fields = ("preview",)
    fieldsets = (
        (
            "Основное",
            {
                "fields": (
                    "name",
                    "slug",
                    "subtitle",
                    "subtitle_short",
                    "description",
                )
            },
        ),
        (
            "Характеристики",
            {"fields": ("pet", "age", "ingredient", "weight")},
        ),
        ("Цена", {"fields": ("price", "old_price")}),
        (
            "Карточка товара",
            {
                "fields": (
                    "badge",
                    "image",
                    "preview",
                    "is_hit",
                    "is_new",
                    "featured_order",
                    "popularity",
                )
            },
        ),
    )

    @admin.display(description="Фото")
    def preview(self, obj):
        url = obj.image.url if obj.image else static("img/product-placeholder.jpg")
        return format_html(
            '<img src="{}" style="width:64px;height:64px;object-fit:cover;border-radius:6px" alt="">',
            url,
        )


class OrderItemInline(admin.TabularInline):
    model = OrderItem
    extra = 0
    can_delete = False
    fields = ("name", "price", "quantity")
    readonly_fields = ("name", "price", "quantity")


@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    list_display = ("number", "name", "phone", "total", "status", "created_at")
    list_editable = ("status",)
    list_filter = ("status", "delivery_method", "payment_method", "created_at")
    search_fields = ("name", "phone", "email", "id")
    date_hierarchy = "created_at"
    list_per_page = 30
    readonly_fields = (
        "token",
        "number",
        "subtotal",
        "discount",
        "delivery_cost",
        "total",
        "created_at",
        "updated_at",
    )
    inlines = [OrderItemInline]
