from django.urls import path
from .views import RealEstateQueryView

urlpatterns = [
    path('query/', RealEstateQueryView.as_view(), name='realestate-query'),
]
