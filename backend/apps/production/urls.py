from django.urls import path

from . import api

app_name = "production"

urlpatterns = [
    path("products/", api.ProductListView.as_view(), name="products"),
    path("products/<slug:slug>/", api.ProductDetailView.as_view(), name="product"),
    path("products/<slug:slug>/unlock/", api.ProductUnlockView.as_view(), name="unlock"),
    path("products/<slug:slug>/contacts/", api.ProductContactsView.as_view(), name="contacts"),
    path("products/<slug:slug>/estimate.xlsx", api.ProductEstimateView.as_view(), name="estimate"),
]
