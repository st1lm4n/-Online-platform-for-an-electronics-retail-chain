from rest_framework import serializers

from .models import NetworkNode, Contact, Product


class ContactSerializer(serializers.ModelSerializer):
    class Meta:
        model = Contact
        fields = "__all__"


class ProductSerializer(serializers.ModelSerializer):
    class Meta:
        model = Product
        fields = "__all__"


class NetworkNodeSerializer(serializers.ModelSerializer):
    contacts = ContactSerializer()
    products = ProductSerializer(many=True)
    supplier_name = serializers.CharField(source="supplier.name", read_only=True)

    class Meta:
        model = NetworkNode
        fields = [
            "id",
            "name",
            "object_type",
            "contacts",
            "products",
            "supplier",
            "supplier_name",
            "debt",
            "created_at",
        ]
        read_only_fields = ["id", "debt", "created_at"]

    def update(self, instance, validated_data):
        # Явно удаляем debt из validated_data
        if "debt" in validated_data:
            raise serializers.ValidationError(
                {"debt": "Обновление задолженности через API запрещено"}
            )
        # Обновляем контакты если предоставлены
        if "contacts" in validated_data:
            contacts_data = validated_data.pop("contacts")
            contact, created = Contact.objects.get_or_create(
                email=contacts_data["email"], defaults=contacts_data
            )
            instance.contacts = contact

        # Обновляем продукты если предоставлены
        if "products" in validated_data:
            products_data = validated_data.pop("products")
            instance.products.clear()
            for product_data in products_data:
                product, created = Product.objects.get_or_create(
                    name=product_data["name"],
                    model=product_data["model"],
                    defaults=product_data,
                )
                instance.products.add(product)

        # Обновляем остальные поля
        for attr, value in validated_data.items():
            setattr(instance, attr, value)

        instance.save()
        return instance

    def create(self, validated_data):

        # Обрабатываем контакты
        contacts_data = validated_data.pop("contacts")

        contact, created = Contact.objects.get_or_create(
            email=contacts_data["email"], defaults=contacts_data
        )

        # Обрабатываем продукты
        products_data = validated_data.pop("products")

        # Создаем основной объект
        network_node = NetworkNode.objects.create(contacts=contact, **validated_data)

        # Добавляем продукты
        for product_data in products_data:
            product, created = Product.objects.get_or_create(
                name=product_data["name"],
                model=product_data["model"],
                defaults=product_data,
            )
            network_node.products.add(product)

        return network_node
