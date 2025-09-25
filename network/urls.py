from django.urls import path
from . import views
from .views import (
    NetworkNodeListView,
    NetworkNodeDetailView,
    NetworkNodeCreateView,
    NetworkNodeUpdateView,
    NetworkNodeDeleteView,
)

app_name = "network"

urlpatterns = [
    # Web interface URLs
    path("", views.index, name="index"),
    path("nodes/", NetworkNodeListView.as_view(), name="node_list"),
    path("nodes/<int:pk>/", NetworkNodeDetailView.as_view(), name="node_detail"),
    path("nodes/create/", NetworkNodeCreateView.as_view(), name="node_create"),
    path("nodes/<int:pk>/update/", NetworkNodeUpdateView.as_view(), name="node_update"),
    path("nodes/<int:pk>/delete/", NetworkNodeDeleteView.as_view(), name="node_delete"),
]
