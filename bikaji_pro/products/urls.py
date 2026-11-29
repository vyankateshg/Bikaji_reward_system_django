from django.urls import path
from . import views

urlpatterns = [
    path("", views.product_list, name="product_list"),
    path("add/", views.add_product, name="add_product"),
    path("<int:product_id>/batches/create/", views.create_batch, name="create_batch"),
    path("batches/<int:batch_id>/", views.batch_detail, name="batch_detail"),
    path("<int:product_id>/toggle-status/", views.toggle_product_status, name="toggle_product_status"),
]
