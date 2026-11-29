from django import forms
from django.contrib.auth import authenticate, get_user_model
from django.contrib.auth.password_validation import validate_password
from django.core.exceptions import ValidationError
from django.db.models import Q

from .models import Order

User = get_user_model()


class RegisterForm(forms.Form):
    name = forms.CharField(
        label="Ваше имя",
        max_length=100,
        widget=forms.TextInput(attrs={"placeholder": "Как к вам обращаться", "autocomplete": "name"}),
    )
    email = forms.EmailField(
        label="Электронная почта",
        widget=forms.EmailInput(attrs={"placeholder": "name@example.ru", "autocomplete": "email"})
    )
    password = forms.CharField(
        label="Пароль",
        widget=forms.PasswordInput(attrs={"placeholder": "Не менее 8 символов", "autocomplete": "new-password"})
    )

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.label_suffix = ""

    def clean_email(self):
        email = self.cleaned_data["email"].strip().lower()
        if User.objects.filter(Q(email__iexact=email) | Q(username__iexact=email)).exists():
            raise ValidationError("Аккаунт с такой почтой уже существует.")
        return email

    def clean_password(self):
        password = self.cleaned_data["password"]
        validate_password(password)
        return password

    def save(self):
        data = self.cleaned_data
        return User.objects.create_user(
            username=data["email"],
            email=data["email"],
            first_name=data["name"].strip(),
            password=data["password"],
        )


class LoginForm(forms.Form):
    email = forms.CharField(
        label="Электронная почта или логин",
        widget=forms.TextInput(
            attrs={"placeholder": "name@example.ru или логин", "autocomplete": "username"}
        ),
    )
    password = forms.CharField(
        label="Пароль",
        widget=forms.PasswordInput(attrs={"placeholder": "Введите пароль", "autocomplete": "current-password"}),
    )

    def __init__(self, request=None, *args, **kwargs):
        self.request = request
        self.user = None
        super().__init__(*args, **kwargs)
        self.label_suffix = ""

    def clean(self):
        cleaned = super().clean()
        identifier = (cleaned.get("email") or "").strip()
        password = cleaned.get("password")
        if identifier and password:
            username = (
                User.objects.filter(Q(email__iexact=identifier) | Q(username__iexact=identifier))
                .values_list("username", flat=True)
                .first()
            )
            self.user = authenticate(
                self.request, username=username or identifier.lower(), password=password
            )
            if self.user is None:
                raise ValidationError("Неверная почта, логин или пароль.")
        return cleaned


class CheckoutForm(forms.ModelForm):
    consent = forms.BooleanField(
        error_messages={"required": "Подтвердите согласие на обработку данных."}
    )

    class Meta:
        model = Order
        fields = [
            "name",
            "phone",
            "email",
            "city",
            "address",
            "delivery_method",
            "payment_method",
            "comment",
        ]
        widgets = {
            "name": forms.TextInput(
                attrs={"placeholder": "Как к вам обращаться", "autocomplete": "name"}
            ),
            "phone": forms.TextInput(
                attrs={"placeholder": "+7 (999) 000-00-00", "autocomplete": "tel"}
            ),
            "email": forms.EmailInput(
                attrs={"placeholder": "name@example.ru", "autocomplete": "email"}
            ),
            "city": forms.TextInput(
                attrs={"placeholder": "Москва", "autocomplete": "address-level2"}
            ),
            "address": forms.TextInput(
                attrs={"placeholder": "Улица, дом, квартира", "autocomplete": "street-address"}
            ),
            "comment": forms.Textarea(
                attrs={"placeholder": "Комментарий к заказу", "rows": 3}
            ),
            "delivery_method": forms.RadioSelect,
            "payment_method": forms.RadioSelect,
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.label_suffix = ""
        self.fields["address"].required = False
        self.fields["comment"].required = False

    def clean_phone(self):
        phone = self.cleaned_data["phone"].strip()
        digits = "".join(char for char in phone if char.isdigit())
        if len(digits) < 10:
            raise ValidationError("Укажите телефон полностью.")
        return phone

    def clean(self):
        cleaned = super().clean()
        delivery = cleaned.get("delivery_method")
        address = (cleaned.get("address") or "").strip()
        if delivery != Order.DELIVERY_PICKUP and not address:
            self.add_error("address", "Укажите адрес доставки.")
        return cleaned
