from datetime import date, datetime

from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.contrib.auth import authenticate, login
from django.contrib.auth.decorators import login_required
from .models import *
from .models import ScrapItem, Category
from django.views.decorators.http import require_POST
from .forms import  ScrapPickupForm, ScrapImageForm
from django.http import JsonResponse
import json
from datetime import datetime


# Define a view function for the home page
def home(request):
    return render(request, 'index.html')



# Define a view function for the login page
def login_page(request):
    # Check if the HTTP request method is POST (form submission)
    if request.method == "POST":
        username = request.POST.get('username')
        password = request.POST.get('password')

        # Check if a user with the provided username exists
        if not User.objects.filter(username=username).exists():
            # Display an error message if the username does not exist
            messages.error(request, 'Invalid Username')
            return redirect('login')

        # Authenticate the user with the provided username and password
        user = authenticate(username=username, password=password)

        if user is None:
            # Display an error message if authentication fails (invalid password)
            messages.error(request, "Invalid Password")
            return redirect('login')
        else:
            # Log in the user and redirect to the home page upon successful login
            login(request, user)
            return redirect('sell')

    # Render the login page template (GET request)
    return render(request, 'login.html')


# Define a view function for the registration page
def register_page(request):
    # Check if the HTTP request method is POST (form submission)
    if request.method == 'POST':

        username = request.POST.get('username')
        password = request.POST.get('password')

        # Check if a user with the provided username already exists
        user = User.objects.filter(username=username)

        if user.exists():
            # Display an information message if the username is taken
            messages.info(request, "Username already taken!")
            return redirect('register')

        # Create a new User object with the provided information
        user = User.objects.create_user(

            username=username
        )

        # Set the user's password and save the user object
        user.set_password(password)
        user.save()

        # Display an information message indicating successful account creation
        messages.info(request, "Account created Successfully!")
        return redirect('register')

    # Render the registration page template (GET request)
    return render(request, 'register.html')

def sell(request):
    return render(request, 'sell_scrap.html')


def sell_scrap(request):
    category_filter = request.GET.get('category', 'all')

    items = ScrapItem.objects.filter(is_active=True)

    if category_filter and category_filter != 'all':
        items = items.filter(category__name__iexact=category_filter)

    categories = Category.objects.all()
    cart, _ = Cart.objects.get_or_create(user=request.user)
    user_cart_item_ids = cart.cart_items.values_list('scrap_item_id', flat=True)

    context = {
        'items': items,
        'categories': categories,
        'selected_category': category_filter,
        'user_cart_item_ids': user_cart_item_ids,

    }
    return render(request, 'sell_scrap.html', context)

@require_POST
@login_required
def toggle_cart_item(request):
    item_id = request.POST.get("item_id")
    item = get_object_or_404(ScrapItem, id=item_id)
    cart, _ = Cart.objects.get_or_create(user=request.user)
    cart_item, created = CartItem.objects.get_or_create(cart=cart, scrap_item=item)

    if not created:
        cart_item.delete()
        action = "removed"
    else:
        action = "added"

        total_items = cart.total_items()
        total_price = cart.total_price()

    return JsonResponse({
        "status": "success",
        "action": action,
        "total": cart.total_items(),
        "total_price": f"₹{total_price:.2f}",
    })


@login_required
def upload_scrap_item(request):
    if request.method == 'POST':
        form = ScrapImageForm(request.POST, request.FILES)
        if form.is_valid():
            scrap_request = form.save(commit=False)
            scrap_request.user = request.user
            # Provide temporary placeholder values for required fields
            scrap_request.address = "Pending address"
            scrap_request.pickup_date = date.today()  # temporary
            scrap_request.pickup_time_slot = "8:00 AM - 10:00 AM"  # temporary
            scrap_request.save()
            request.session['scrap_request_id'] = scrap_request.id
            return redirect('summary')
    else:
        form = ScrapImageForm()
    return render(request, 'scrap_item_upload.html', {'form': form})




@login_required
def pickup_request(request):
    scrap_request_id = request.session.get('scrap_request_id')
    if not scrap_request_id:
        return redirect('upload')

    try:
        scrap_request = ScrapPickupRequest.objects.get(id=scrap_request_id, user=request.user)
    except ScrapPickupRequest.DoesNotExist:
        return redirect('upload')

    if request.method == 'POST' and request.content_type == 'application/json':
        data = json.loads(request.body)
        pickup_date = data.get('pickup_date')
        pickup_time_slot = data.get('pickup_time_slot')

        if pickup_date and pickup_time_slot:
            scrap_request.pickup_date = pickup_date
            scrap_request.day = datetime.strptime(pickup_date, "%Y-%m-%d").strftime('%A')
            scrap_request.pickup_time_slot = pickup_time_slot
            scrap_request.save()
            return JsonResponse({'success': True})

        return JsonResponse({'success': False}, status=400)

    form = ScrapPickupForm(instance=scrap_request)

    try:
        cart = Cart.objects.get(user=request.user)
        user_cart_item_ids = list(cart.items.values_list('id', flat=True))  # id of ScrapItem
    except Cart.DoesNotExist:
        user_cart_item_ids = []

    materials = ScrapItem.objects.all()

    return render(request, 'request_summary.html', {
        'address': scrap_request.address,
        'pickup_date': scrap_request.pickup_date,
        'day': scrap_request.day,
        'pickup': scrap_request,
        'form': form,
        'user_cart_item_ids': user_cart_item_ids,
        'materials': materials,
    })



@login_required
def address(request):
    scrap_request_id = request.session.get('scrap_request_id')
    if not scrap_request_id:
        return redirect('upload')

    scrap_request = get_object_or_404(ScrapPickupRequest, id=scrap_request_id, user=request.user)

    if request.method == 'POST':
        address = request.POST.get('address')
        if address:
            scrap_request.address = address
            scrap_request.save()
            return redirect('summary')
    else:
        address = scrap_request.address

    return render(request, 'address.html', {'address': address})