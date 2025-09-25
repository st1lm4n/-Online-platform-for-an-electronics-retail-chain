import django_filters

from .models import NetworkNode


class NetworkNodeFilter(django_filters.FilterSet):
    country = django_filters.CharFilter(
        field_name="contacts__country", lookup_expr="iexact"
    )

    class Meta:
        model = NetworkNode
        fields = ["country", "contacts__city"]
