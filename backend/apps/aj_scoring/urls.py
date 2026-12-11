from django.urls import path

from .api.views import (CompanyDetailView, CompanyListView, CompanySourcesView, MethodologyView, SimulateView,
                        SyntheticView)

app_name = "aj_scoring"

urlpatterns = [
    path("companies/", CompanyListView.as_view(), name="companies"),
    path("companies/<str:code>/", CompanyDetailView.as_view(), name="company"),
    path("companies/<str:code>/sources/", CompanySourcesView.as_view(), name="sources"),
    path("companies/<str:code>/simulate/", SimulateView.as_view(), name="simulate"),
    path("methodology/", MethodologyView.as_view(), name="methodology"),
    path("synthetic/", SyntheticView.as_view(), name="synthetic"),
]
