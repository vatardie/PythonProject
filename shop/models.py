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

    PACK_CHOICES = [
        ("yellow", "Жёлтая"),
        ("dark", "Тёмная"),
        ("sand", "Песочная"),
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
    image = models.ImageField("Фото", upload_to="products/", blank=True)
    pack_theme = models.CharField(
        "Цвет упаковки", max_length=10, choices=PACK_CHOICES, default="yellow"
    )
    flavor = models.CharField("Вкус на упаковке", max_length=30)
    meat_percent = models.PositiveSmallIntegerField("Процент мяса", default=65)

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


class ContactMessage(models.Model):
    name = models.CharField("Имя", max_length=100)
    email = models.EmailField("Почта")
    subject = models.CharField("Тема", max_length=120)
    message = models.TextField("Сообщение")
    created_at = models.DateTimeField("Отправлено", auto_now_add=True)
    is_processed = models.BooleanField("Обработано", default=False)

    class Meta:
        ordering = ["-created_at"]
        verbose_name = "Сообщение"
        verbose_name_plural = "Сообщения"

    def __str__(self):
        return f"{self.name}: {self.subject}"
