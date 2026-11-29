import uuid

from django.conf import settings
from django.db import models


class Product(models.Model):
    PET_DOG = "dog"
    PET_CAT = "cat"
    PET_CHOICES = [
        (PET_DOG, "Для собак"),
        (PET_CAT, "Для кошек"),
    ]

    AGE_CHOICES = [
        ("puppy", "Щенки и котята"),
        ("adult", "Взрослые"),
        ("senior", "Пожилые"),
    ]

    INGREDIENT_CHOICES = [
        ("turkey", "Индейка"),
        ("salmon", "Лосось"),
        ("lamb", "Ягнёнок"),
    ]

    name = models.CharField("Название", max_length=120)
    slug = models.SlugField("Слаг", max_length=140, unique=True)
    subtitle = models.CharField("Подзаголовок", max_length=160)
    subtitle_short = models.CharField("Короткий подзаголовок", max_length=160, blank=True)
    description = models.TextField("Описание", blank=True)

    pet = models.CharField("Для кого", max_length=8, choices=PET_CHOICES)
    age = models.CharField("Возраст", max_length=12, choices=AGE_CHOICES, default="adult")
    ingredient = models.CharField(
        "Основной ингредиент", max_length=12, choices=INGREDIENT_CHOICES
    )
    weight = models.CharField("Вес", max_length=20)
    price = models.PositiveIntegerField("Цена, ₽")
    old_price = models.PositiveIntegerField("Старая цена, ₽", null=True, blank=True)

    badge = models.CharField("Метка", max_length=30, blank=True)
    image = models.ImageField(
        "Фото товара",
        upload_to="products/",
        help_text="Обязательно. Загрузите фото — оно появится в карточке, корзине и на странице товара.",
    )

    is_hit = models.BooleanField("Хит продаж", default=False)
    is_new = models.BooleanField("Новинка", default=False)
    featured_order = models.PositiveSmallIntegerField("Порядок на главной", default=0)
    popularity = models.PositiveIntegerField("Популярность", default=0)
    created_at = models.DateTimeField("Добавлен", auto_now_add=True)

    class Meta:
        ordering = ["featured_order", "id"]
        verbose_name = "Товар"
        verbose_name_plural = "Товары"

    def __str__(self):
        return self.name

    @property
    def pet_label(self):
        return "ДЛЯ СОБАК" if self.pet == self.PET_DOG else "ДЛЯ КОШЕК"

    @property
    def has_discount(self):
        return self.old_price is not None and self.old_price > self.price


class Order(models.Model):
    STATUS_NEW = "new"
    STATUS_PROCESSING = "processing"
    STATUS_SHIPPED = "shipped"
    STATUS_DONE = "done"
    STATUS_CANCELED = "canceled"
    STATUS_CHOICES = [
        (STATUS_NEW, "Новый"),
        (STATUS_PROCESSING, "В обработке"),
        (STATUS_SHIPPED, "Отправлен"),
        (STATUS_DONE, "Выполнен"),
        (STATUS_CANCELED, "Отменён"),
    ]

    DELIVERY_COURIER = "courier"
    DELIVERY_PICKUP = "pickup"
    DELIVERY_REGIONS = "regions"
    DELIVERY_CHOICES = [
        (DELIVERY_COURIER, "Курьером до двери"),
        (DELIVERY_PICKUP, "В пункт выдачи"),
        (DELIVERY_REGIONS, "В регионы России"),
    ]
    DELIVERY_PRICES = {
        DELIVERY_COURIER: 290,
        DELIVERY_PICKUP: 190,
        DELIVERY_REGIONS: 390,
    }

    PAYMENT_CARD = "card"
    PAYMENT_CASH = "cash"
    PAYMENT_SBP = "sbp"
    PAYMENT_CHOICES = [
        (PAYMENT_CARD, "Банковской картой"),
        (PAYMENT_CASH, "При получении"),
        (PAYMENT_SBP, "Через СБП"),
    ]

    token = models.UUIDField("Токен", default=uuid.uuid4, unique=True, editable=False)
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        verbose_name="Пользователь",
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="orders",
    )

    name = models.CharField("Имя", max_length=100)
    phone = models.CharField("Телефон", max_length=30)
    email = models.EmailField("Почта")
    city = models.CharField("Город", max_length=120)
    address = models.CharField("Адрес", max_length=255)
    comment = models.TextField("Комментарий", blank=True)

    delivery_method = models.CharField(
        "Доставка", max_length=20, choices=DELIVERY_CHOICES, default=DELIVERY_COURIER
    )
    payment_method = models.CharField(
        "Оплата", max_length=20, choices=PAYMENT_CHOICES, default=PAYMENT_CARD
    )

    promo_code = models.CharField("Промокод", max_length=30, blank=True)
    subtotal = models.PositiveIntegerField("Товары, ₽", default=0)
    discount = models.PositiveIntegerField("Скидка, ₽", default=0)
    delivery_cost = models.PositiveIntegerField("Доставка, ₽", default=0)
    total = models.PositiveIntegerField("Итого, ₽", default=0)

    status = models.CharField(
        "Статус", max_length=20, choices=STATUS_CHOICES, default=STATUS_NEW
    )
    created_at = models.DateTimeField("Создан", auto_now_add=True)
    updated_at = models.DateTimeField("Обновлён", auto_now=True)

    class Meta:
        ordering = ["-created_at"]
        verbose_name = "Заказ"
        verbose_name_plural = "Заказы"

    def __str__(self):
        return f"Заказ №{self.number}"

    @property
    def number(self):
        return f"HV-{self.pk:06d}" if self.pk else ""

    @property
    def delivery_price(self):
        return self.DELIVERY_PRICES.get(self.delivery_method, 0)

    @property
    def item_count(self):
        return sum(item.quantity for item in self.items.all())


class OrderItem(models.Model):
    order = models.ForeignKey(
        Order, verbose_name="Заказ", on_delete=models.CASCADE, related_name="items"
    )
    product = models.ForeignKey(
        Product,
        verbose_name="Товар",
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="order_items",
    )
    name = models.CharField("Название", max_length=120)
    subtitle = models.CharField("Описание", max_length=160, blank=True)
    price = models.PositiveIntegerField("Цена, ₽")
    quantity = models.PositiveIntegerField("Количество", default=1)

    class Meta:
        verbose_name = "Позиция заказа"
        verbose_name_plural = "Позиции заказа"

    def __str__(self):
        return f"{self.name} × {self.quantity}"

    @property
    def line_total(self):
        return self.price * self.quantity

