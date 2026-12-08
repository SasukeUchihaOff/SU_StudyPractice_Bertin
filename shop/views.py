from datetime import date
from django.shortcuts import render, redirect
from .models import Products, Users, Categories, Stockitems, Orders, Orderpositions


def main_view(request):
    products = Products.objects.all()
    if request.GET.get('search', ''):
        s = request.GET.get('search', '')
        products = products.filter(productname__icontains=s) | products.filter(description__icontains=s)
    if request.GET.get('category', ''):
        products = products.filter(categoryid=request.GET.get('category', ''))
    if request.GET.get('ordering', ''):
        products = products.order_by(request.GET.get('ordering', ''))

    return render(request, 'main.html', {
        'products': products,
        'categories': Categories.objects.all(),
    })


def login_view(request):
    error = ''
    if request.method == 'POST':
        login_input = request.POST.get('login', '').strip()
        user = Users.objects.filter(login=login_input).first()
        if user:
            request.session['user_id'] = user.userid
            request.session['user_fio'] = f"{user.lastname or ''} {user.firstname or ''} {user.middlename or ''}".strip()
            request.session['user_role'] = user.roleid.role if user.roleid else ''
            return redirect('main')
        error = 'Пользователь с таким логином не найден. Проверьте правильность ввода.'
    return render(request, 'login.html', {'error': error})


def logout_view(request):
    request.session.flush()
    return redirect('main')


def product_detail(request, pk):
    product = Products.objects.filter(productid=pk).first()
    if not product:
        return redirect('main')

    if request.method == 'POST' and request.session.get('user_id'):
        si_id = request.POST.get('si_id')
        amount = int(request.POST.get('amount', 1))
        si = Stockitems.objects.filter(id=si_id).first()
        if si and 0 < amount <= (si.available or 0):
            cart = request.session.get('cart', {})
            cart[si_id] = cart.get(si_id, 0) + amount
            request.session['cart'] = cart
            return redirect('cart')

    return render(request, 'product_detail.html', {'product': product})


def cart_view(request):
    cart = request.session.get('cart', {})

    if request.method == 'POST':
        if request.POST.get('action') == 'cancel':
            request.session['cart'] = {}
            return redirect('main')
        if request.POST.get('action') == 'confirm' and cart:
            order = Orders.objects.create(
                orderdate=date.today().strftime('%d.%m.%Y'),
                userid_id=request.session.get('user_id')
            )
            for si_id, count in cart.items():
                si = Stockitems.objects.filter(id=si_id).first()
                if si:
                    price = si.productid.price if si.productid.has_prev_month_orders else si.productid.discounted_price
                    Orderpositions.objects.create(
                        orderid=order, productid=si.productid, variantid=si.variantid,
                        amount=count, priceperunit=price
                    )
                    si.available -= count
                    si.save()
            request.session['cart'] = {}
            return redirect('main')

    items = []
    total = 0
    for si_id, count in cart.items():
        si = Stockitems.objects.filter(id=si_id).first()
        if si:
            price = si.productid.price if si.productid.has_prev_month_orders else si.productid.discounted_price
            items.append({'si': si, 'count': count, 'sum': price * count})
            total += price * count

    return render(request, 'cart.html', {'items': items, 'total': total})