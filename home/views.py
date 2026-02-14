
# Create your views here.
from django.shortcuts import render, redirect
from urllib import request
from django.http import HttpResponse
from .models import *
from django.contrib.auth.models import User, auth
from .forms import *
from django.contrib.auth.decorators import login_required
from .serializers import ProductSerializer
from rest_framework.response import Response
from rest_framework import status
from rest_framework.decorators import api_view, parser_classes
from rest_framework.parsers import MultiPartParser, FormParser
import ollama


@login_required(login_url='/welcome/')
def homefn(request):
    c = category.objects.all()
    p = product.objects.all()
    recent_ids = request.session.get('recent_products', [])
    recent_products = product.objects.filter(id__in=recent_ids)
    a = request.GET.get('q')
    if a:
        p = product.objects.filter(name__contains=a)
    return render(request, 'home.html', {
        'cat': c,
        'prod': p,
        'recent_products': recent_products
    })


def viewproductfn(request, pid):
    p = product.objects.get(id=pid)
    recent = request.session.get('recent_products', [])
    if pid not in recent:
        recent.append(pid)
    request.session['recent_products'] = recent[-5:]
    return render(request, 'viewproduct.html', {'product': p})


def categoryviewfn(request, cid):
    x = product.objects.filter(cat=cid)
    return render(request, 'categoryview.html', {'data': x})


def register_fn(request):
    if request.method == "POST":
        fname = request.POST.get('first_name')
        lname = request.POST.get('last_name')
        username = request.POST.get('username')
        email = request.POST.get('email')
        password1 = request.POST.get('password1')
        password2 = request.POST.get('password2')
        if password1 == password2:
            if User.objects.filter(username=username).exists():
                return render(request, 'register.html', {'msg': 'user already exists'})
            else:
                User.objects.create_user(
                    username=username,
                    email=email,
                    password=password1,
                    first_name=fname,
                    last_name=lname
                )

                return redirect('/')
        else:
            return render(request, 'register.html', {'msg': 'password not matching'})
    return render(request, 'register.html')

def login_fn(request):
    if request.method == "POST":
        username = request.POST.get('username')
        password = request.POST.get('password')
        user = auth.authenticate(username=username, password=password)
        if user:
            auth.login(request, user)
            return redirect('/home')
        else:
            return render(request, 'login.html', {'msg': 'invalid credentials'})
    return render(request, 'login.html')


def logout_fn(request):
    auth.logout(request)
    return redirect('/welcome')

def welcome_fn(request):

    return render(request, 'welcome.html')

@login_required(login_url='/welcome/')
def addproduct_fn(request):
    if request.method == "POST":
        f = productForm(request.POST, request.FILES)
        if f.is_valid():
            x = f.save(commit=False)
            x.us = request.user
            if not x.description:
                prompt = (
                    f"Write a short, professional e-commerce product description.\n"
                    f"Product name: {x.name}\n"
                    f"Price: {x.price}\n"
                    f"Category: {x.cat.name}\n"
                    f"Limit: 40–50 words."
                )

                res = ollama.chat(model='llama3.2:3b', messages=[
                    {
                        'role': 'user',
                        'content': prompt
                    }
                ])
                x.description = res['message']['content']
            x.save()
            return redirect('/home')
    else:
        f = productForm()
    return render(request, 'addproduct.html', {'form': f})

@login_required(login_url='/welcome/')
def editproduct_fn(request, pid):
    if request.method == "POST":
        x = product.objects.get(id=pid)
        f = editproductForm(request.POST, request.FILES, instance=x)
        if f.is_valid():
            x = f.save(commit=False)
            x.us = request.user
            x.save()
            return redirect('/home')
    else:
        x = product.objects.get(id=pid)
        if request.user == x.us:
            f = editproductForm(instance=x)
            return render(request, 'editproduct.html', {'form': f})
        else:
            return HttpResponse("ERROR 404 NOT FOUND")

@login_required(login_url='/welcome/')
def delete_productfn(request, pid):
    x = product.objects.get(id=pid)
    x.delete()
    return redirect('/home')

@login_required(login_url='/welcome/')
def profilefn(request):
    if profile.objects.filter(us=request.user).exists():
        pro = product.objects.filter(us=request.user)

        return render(request, 'profile.html', {'prod': pro})
    else:
        return redirect('/addprofile')
    
@login_required(login_url='/welcome/')
def addprofilefn(request):
    if request.method == "POST":
        f = profileForm(request.POST, request.FILES)
        if f.is_valid():
            x = f.save(commit=False)
            x.us = request.user
            x.save()
            return redirect('/profile')
    else:
        f = profileForm()
    return render(request, 'addprofile.html', {'form': f})


@login_required(login_url='/welcome/')
def add_to_cartfn(request, pid):
    prod = product.objects.get(id=pid)
    print(prod)
    cart_item = cart.objects.filter(
        user=request.user,
        product=prod
    ).first()
     
    if cart_item:

        cart_item.quantity += 1
        cart_item.save()
    else:

        cart.objects.create(
            user=request.user,
            product=prod,
            quantity=1
        )

    return redirect('/view_cart/')


@login_required(login_url='/welcome/')
def view_cartfn(request):
    cart_items = cart.objects.filter(user=request.user)

    grand_total = 0
    for c in cart_items:
        c.item_total = c.product.price * c.quantity
        grand_total += c.item_total

    return render(request, 'cart.html', {
        'cart_items': cart_items,
        'grand_total': grand_total
    })
@login_required(login_url='/welcome/')
def delete_cart_itemfn(request, cid):
    cart_item = cart.objects.get(id=cid, user=request.user)
    cart_item.delete()
    return redirect('/view_cart/')

@login_required(login_url='/welcome/')
def update_cart_qty(request, cid):
    if request.method == "POST":
        qty = int(request.POST.get('quantity', 1))

        if qty < 1:
            return redirect('/view_cart/')

        cart_item = cart.objects.get(id=cid, user=request.user)
        cart_item.quantity = qty
        cart_item.save()

    return redirect('/view_cart/')

@api_view(['GET'])
def ourprodapifn(request):
    x = product.objects.all()
    y = ProductSerializer(x, many=True)
    return Response(y.data)

@api_view(['GET'])
def viewprodapifn(request, pid):
    x = product.objects.get(id=pid)
    y = ProductSerializer(x)
    return Response(y.data)

@api_view(['POST'])
@parser_classes([MultiPartParser, FormParser])
def addprodapifn(request):
    x = ProductSerializer(data=request.data)
    if x.is_valid():
        x.save()
        return Response(
            x.data, status=status.HTTP_201_CREATED
        )
    return Response(
        x.errors,
        status=status.HTTP_400_BAD_REQUEST
    )


@api_view(['POST'])
@parser_classes([MultiPartParser, FormParser])
def editprodapifn(request, pid):
    a = product.objects.get(id=pid)
    x = ProductSerializer(data=request.data, instance=a)
    if x.is_valid():
        x.save()
        return Response(
            x.data, status=status.HTTP_201_CREATED
        )
    
@api_view(['DELETE'])
def deleteprodapifn(request, pid):
    a = product.objects.get(id=pid)
    a.delete()
    return Response(
        {'msg': 'deleted successfully'}, status=status.HTTP_200_OK
    )

@login_required(login_url='/welcome/')
def buy_nowfn(request, cid):
    cart_item = cart.objects.get(id=cid, user=request.user)
    
    Order.objects.create(
        user=request.user,
        product=cart_item.product,
        quantity=cart_item.quantity,
        price=cart_item.product.price
    )

    cart_item.delete()

    return HttpResponse("Order placed successfully")

def chatfn(request):
    if request.method == "POST":
        m = request.POST.get('xyz')
        res = ollama.chat(model='llama3.2:3b', messages=[
            {
                'role': 'user',
                'content': m
            }
        ])
        return render(request, 'chat.html', {'msg': res['message']['content']})
        # print(res)
        # return HttpResponse(res['message']['content'])
    return render(request, 'chat.html')

def searchfn(request):
    n = request.GET.get('q')
    x = product.objects.filter(name__contains=n)
    return render(request, 'search.html', {'prod': x})






