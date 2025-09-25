from django.db import models


class Contact(models.Model):
    email = models.EmailField(unique=True)
    country = models.CharField(max_length=100)
    city = models.CharField(max_length=100)
    street = models.CharField(max_length=100)
    house_number = models.CharField(max_length=10)

    def __str__(self):
        return self.email

    class Meta:
        verbose_name = "Контакт"
        verbose_name_plural = "Контакты"


class Product(models.Model):
    name = models.CharField(max_length=100)
    model = models.CharField(max_length=100)
    release_date = models.DateField()

    def __str__(self):
        return f"{self.name} ({self.model})"

    class Meta:
        verbose_name = "Продукт"
        verbose_name_plural = "Продукты"


class NetworkNode(models.Model):
    OBJECT_TYPE_CHOICES = [
        (0, "Завод"),
        (1, "Розничная сеть"),
        (2, "Индивидуальный предприниматель"),
    ]

    name = models.CharField(max_length=100, verbose_name="Название")
    object_type = models.IntegerField(
        choices=OBJECT_TYPE_CHOICES, verbose_name="Тип объекта"
    )
    contacts = models.ForeignKey(
        Contact, on_delete=models.CASCADE, verbose_name="Контакты"
    )
    products = models.ManyToManyField(Product, blank=True, verbose_name="Продукты")
    supplier = models.ForeignKey(
        "self",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        verbose_name="Поставщик",
    )
    debt = models.DecimalField(
        max_digits=10, decimal_places=2, default=0.00, verbose_name="Задолженность"
    )
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="Время создания")

    def __str__(self):
        return f"{self.get_object_type_display()}: {self.name}"

    def get_level(self):
        """Определение уровня иерархии"""
        if self.supplier is None:
            return 0
        return self.supplier.get_level() + 1

    def clean(self):
        # Завод не должен иметь поставщика
        if self.object_type == 0 and self.supplier is not None:
            raise ValidationError({"supplier": "Завод не может иметь поставщика."})

        # Розничная сеть и ИП должны иметь поставщика
        if self.object_type in [1, 2] and self.supplier is None:
            raise ValidationError(
                {"supplier": "Розничная сеть и ИП должны иметь поставщика."}
            )

        # Проверка циклических зависимостей
        if self.supplier:
            seen_ids = set()
            current = self.supplier  # Начинаем с поставщика

            while current is not None:
                if current.pk is None:
                    # Пропускаем объекты без первичного ключа
                    break

                if current.pk in seen_ids:
                    raise ValidationError(
                        {
                            "supplier": "Обнаружена циклическая зависимость в цепочке поставщиков."
                        }
                    )

                seen_ids.add(current.pk)
                current = current.supplier

    def save(self, *args, **kwargs):
        self.full_clean()
        super().save(*args, **kwargs)

    class Meta:
        verbose_name = "Звено сети"
        verbose_name_plural = "Звенья сети"
        ordering = ["-created_at"]
