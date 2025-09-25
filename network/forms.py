from django import forms
from .models import NetworkNode, Contact, Product


class NetworkNodeForm(forms.ModelForm):
    class Meta:
        model = NetworkNode
        fields = ["name", "object_type", "contacts", "products", "supplier", "debt"]
        widgets = {
            "name": forms.TextInput(attrs={"class": "form-control"}),
            "object_type": forms.Select(attrs={"class": "form-select"}),
            "contacts": forms.Select(attrs={"class": "form-select"}),
            "products": forms.SelectMultiple(
                attrs={"class": "form-select", "size": "5"}
            ),
            "supplier": forms.Select(attrs={"class": "form-select"}),
            "debt": forms.NumberInput(attrs={"class": "form-control", "step": "0.01"}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # Ограничиваем выбор поставщика, исключая текущий объект
        if self.instance and self.instance.pk:
            self.fields["supplier"].queryset = NetworkNode.objects.exclude(
                pk=self.instance.pk
            )
        else:
            self.fields["supplier"].queryset = NetworkNode.objects.all()

        # Убедимся, что только существующие контакты и продукты доступны для выбора
        self.fields["contacts"].queryset = Contact.objects.all()
        self.fields["products"].queryset = Product.objects.all()
