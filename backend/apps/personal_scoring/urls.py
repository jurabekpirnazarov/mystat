from django.urls import path

from .api import views as v

app_name = "personal_scoring"

urlpatterns = [
    path("methodology/", v.MethodologyView.as_view(), name="methodology"),
    path("me/login/", v.CabinetLoginView.as_view(), name="login"),
    path("me/logout/", v.CabinetLogoutView.as_view(), name="logout"),
    path("me/score/", v.MeScoreView.as_view(), name="me-score"),
    path("me/sources/", v.MeSourcesView.as_view(), name="me-sources"),
    path("me/dispute/", v.MeDisputeView.as_view(), name="me-dispute"),
    path("analytics/summary/", v.AnalyticsSummaryView.as_view(), name="summary"),
    path("analytics/sample/", v.AnalyticsSampleView.as_view(), name="sample"),
    path("analytics/sample/<str:code>/", v.AnalyticsCardView.as_view(), name="card"),
]
