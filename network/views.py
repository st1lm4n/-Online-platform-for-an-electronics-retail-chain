from django.contrib import messages
from django.contrib.auth.mixins import UserPassesTestMixin
from django.shortcuts import render
from django.urls import reverse_lazy
from django.views.generic import (
    ListView,
    DetailView,
    CreateView,
    UpdateView,
    DeleteView,
)
from rest_framework import viewsets, permissions

from .filters import NetworkNodeFilter
from .forms import NetworkNodeForm
from .models import NetworkNode
from .permissions import IsActiveEmployee
from .serializers import NetworkNodeSerializer


def is_active_employee(user):
    return user.is_authenticated and user.is_active


class EmployeeRequiredMixin(UserPassesTestMixin):
    def test_func(self):
        return is_active_employee(self.request.user)


def index(request):
    # Получаем статистику по типам объектов
    factory_count = NetworkNode.objects.filter(object_type=0).count()
    retail_count = NetworkNode.objects.filter(object_type=1).count()
    entrepreneur_count = NetworkNode.objects.filter(object_type=2).count()

    # Получаем последние добавленные объекты
    recent_nodes = NetworkNode.objects.all().order_by("-created_at")[:5]

    context = {
        "factory_count": factory_count,
        "retail_count": retail_count,
        "entrepreneur_count": entrepreneur_count,
        "recent_nodes": recent_nodes,
    }

    return render(request, "network/index.html", context)


class NetworkNodeViewSet(viewsets.ModelViewSet):
    queryset = NetworkNode.objects.all()
    serializer_class = NetworkNodeSerializer
    permission_classes = [permissions.IsAuthenticated, IsActiveEmployee]
    filterset_class = NetworkNodeFilter

    def update(self, request, *args, **kwargs):
        # Проверяем, что debt не передается в запросе
        if "debt" in request.data:
            return Response(
                {"error": "Обновление задолженности через API запрещено"},
                status=status.HTTP_400_BAD_REQUEST,
            )
        return super().update(request, *args, **kwargs)

    def partial_update(self, request, *args, **kwargs):
        # Для PATCH запросов тоже проверяем
        if "debt" in request.data:
            return Response(
                {"error": "Обновление задолженности через API запрещено"},
                status=status.HTTP_400_BAD_REQUEST,
            )
        return super().partial_update(request, *args, **kwargs)


class NetworkNodeListView(ListView):
    model = NetworkNode
    template_name = "network/node_list.html"
    context_object_name = "nodes"
    paginate_by = 10

    def get_queryset(self):
        queryset = NetworkNode.objects.all().order_by("-created_at")

        # Фильтрация по типу объекта
        object_type = self.request.GET.get("object_type")
        if object_type:
            queryset = queryset.filter(object_type=object_type)

        # Фильтрация по стране
        country = self.request.GET.get("country")
        if country:
            queryset = queryset.filter(contacts__country__icontains=country)

        # Фильтрация по городу
        city = self.request.GET.get("city")
        if city:
            queryset = queryset.filter(contacts__city__icontains=city)

        return queryset

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        # Добавляем параметры фильтрации в контекст для сохранения в пагинации
        context["filter_params"] = self.request.GET.copy()
        if "page" in context["filter_params"]:
            del context["filter_params"]["page"]
        return context


class NetworkNodeDetailView(DetailView):
    model = NetworkNode
    template_name = "network/node_detail.html"
    context_object_name = "node"


class NetworkNodeCreateView(EmployeeRequiredMixin, CreateView):
    model = NetworkNode
    form_class = NetworkNodeForm
    template_name = "network/node_form.html"
    success_url = reverse_lazy("network:node_list")

    def form_valid(self, form):
        messages.success(self.request, "Звено сети успешно создано!")
        return super().form_valid(form)


class NetworkNodeUpdateView(EmployeeRequiredMixin, UpdateView):
    model = NetworkNode
    form_class = NetworkNodeForm
    template_name = "network/node_form.html"

    def get_success_url(self):
        return reverse_lazy("network:node_detail", kwargs={"pk": self.object.pk})

    def form_valid(self, form):
        messages.success(self.request, "Звено сети успешно обновлено!")
        return super().form_valid(form)


class NetworkNodeDeleteView(EmployeeRequiredMixin, DeleteView):
    model = NetworkNode
    template_name = "network/node_confirm_delete.html"
    success_url = reverse_lazy("network:node_list")

    def delete(self, request, *args, **kwargs):
        messages.success(self.request, "Звено сети успешно удалено!")
        return super().delete(request, *args, **kwargs)
