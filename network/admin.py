from django.contrib import admin
from django.urls import reverse
from django.utils.html import format_html

from .models import Contact, Product, NetworkNode


@admin.register(Contact)
class ContactAdmin(admin.ModelAdmin):
    list_display = ["email", "country", "city", "street", "house_number"]
    list_filter = ["country", "city"]
    search_fields = ["email", "country", "city"]


@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    list_display = ["name", "model", "release_date"]
    list_filter = ["release_date"]
    search_fields = ["name", "model"]


@admin.register(NetworkNode)
class NetworkNodeAdmin(admin.ModelAdmin):
    list_display = [
        "name",
        "get_object_type_display",
        "get_supplier_link",
        "debt",
        "created_at",
    ]
    list_filter = ["contacts__city", "object_type"]
    search_fields = ["name"]
    actions = ["clear_debt"]

    def get_supplier_link(self, obj):
        if obj.supplier:
            url = reverse("admin:network_networknode_change", args=[obj.supplier.id])
            return format_html('<a href="{}">{}</a>', url, obj.supplier.name)
        return "-"

    get_supplier_link.short_description = "Поставщик"

    def clear_debt(self, request, queryset):
        updated = queryset.update(debt=0.00)
        self.message_user(request, f"Задолженность очищена для {updated} объектов.")

    clear_debt.short_description = "Очистить задолженность перед поставщиком"
