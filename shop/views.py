from django.shortcuts import render
from .models import Products, Users, Orders

def main_view(request):
    products = Products.objects.all()
    return render(request, "main.html", {"products": products})