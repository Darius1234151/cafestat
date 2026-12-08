from django.urls import path
from . import views

urlpatterns = [
    path('', views.home, name='home'),
    path('orders/', views.order_list, name='order_list'),
    path('orders/<int:pk>/', views.order_detail, name='order_detail'),
    path('about/', views.about, name='about'),
    path("analytics/", views.analytics_page, name="analytics"),
    path("charts/", views.charts_page, name="charts"),
    path("upload/", views.upload, name="upload"),
]