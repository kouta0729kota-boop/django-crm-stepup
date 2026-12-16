from django.urls import path
from . import views

app_name = 'store'

urlpatterns = [
    path('', views.product_list, name='product_list'),
    path('products/', views.product_list, name='product_list'),
    path('products/<str:product_code>/', views.product_detail, name='product_detail'),
    path('report/', views.marketing_report, name='marketing_report'),
    path('dashboard/', views.marketing_dashboard, name='marketing_dashboard'),
]
path('dashboard/', views.marketing_dashboard, name='marketing_dashboard'),