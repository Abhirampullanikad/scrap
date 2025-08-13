from django.urls import path, include

from my_app import views

urlpatterns = [

    path('register/', views.register_page, name='register'),
    path('login/', views.login_page, name='login'),
    path('',views.home,name='home'),
    path('sell/',views.sell_scrap,name='sell'),
    path('toggle-cart-item/', views.toggle_cart_item, name='toggle_cart_item'),
    path('upload/',views.upload_scrap_item,name='upload'),
    path('summary/',views.pickup_request,name='summary'),
    path('address/',views.address,name='address')

]