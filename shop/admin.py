from django.contrib import admin
from .models import (
    Users, Orders, Orderpositions, Products,
    Categories, Factories, Variants, Stockitems, Roles, Subcategories
)


class OrderPositionsInline(admin.TabularInline):
    model = Orderpositions
    extra = 1
    autocomplete_fields = ['productid']


@admin.register(Orders)
class OrdersAdmin(admin.ModelAdmin):
    list_display = ('orderid', 'orderdate', 'userid', 'total_sum')
    inlines = [OrderPositionsInline]


@admin.register(Products)
class ProductsAdmin(admin.ModelAdmin):
    list_display = ('productname', 'factoryid', 'categoryid', 'price')
    search_fields = ('productname',)


@admin.register(Users)
class UsersAdmin(admin.ModelAdmin):
    list_display = ('lastname', 'firstname', 'middlename', 'login', 'roleid')


admin.site.register([Categories, Factories, Variants, Stockitems, Roles, Subcategories])
