from django import forms
from django.contrib.auth import authenticate, get_user_model
from django.contrib.auth.password_validation import validate_password
from django.core.exceptions import ValidationError
from django.db.models import Q

User = get_user_model()


class RegisterForm(forms.Form):
    name = forms.CharField(
        max_length=100,
        widget=forms.TextInput(attrs={"placeholder": "Как к вам обращаться", "autocomplete": "name"}),
    )
    email = forms.EmailField(
        widget=forms.EmailInput(attrs={"placeholder": "name@example.ru", "autocomplete": "email"})
    )
    password1 = forms.CharField(
        widget=forms.PasswordInput(attrs={"placeholder": "Не менее 8 символов", "autocomplete": "new-password"})
    )
    password2 = forms.CharField(
        widget=forms.PasswordInput(attrs={"placeholder": "Повторите пароль", "autocomplete": "new-password"})
    )
    consent = forms.BooleanField(
        error_messages={"required": "Нужно принять условия и политику конфиденциальности."}
    )

    def clean_email(self):
        email = self.cleaned_data["email"].strip().lower()
        if User.objects.filter(Q(email__iexact=email) | Q(username__iexact=email)).exists():
            raise ValidationError("Аккаунт с такой почтой уже существует.")
        return email

    def clean(self):
        cleaned = super().clean()
        password1 = cleaned.get("password1")
        password2 = cleaned.get("password2")
        if password1 and password2 and password1 != password2:
            self.add_error("password2", "Пароли не совпадают.")
        if password1:
            try:
                validate_password(password1)
            except ValidationError as error:
                self.add_error("password1", error)
        return cleaned

    def save(self):
        data = self.cleaned_data
        return User.objects.create_user(
            username=data["email"],
            email=data["email"],
            first_name=data["name"].strip(),
            password=data["password1"],
        )


class LoginForm(forms.Form):
    email = forms.EmailField(
        widget=forms.EmailInput(attrs={"placeholder": "name@example.ru", "autocomplete": "email"})
    )
    password = forms.CharField(
        widget=forms.PasswordInput(attrs={"placeholder": "Введите пароль", "autocomplete": "current-password"})
    )
    remember = forms.BooleanField(required=False, initial=True)

    def __init__(self, request=None, *args, **kwargs):
        self.request = request
        self.user = None
        super().__init__(*args, **kwargs)

    def clean(self):
        cleaned = super().clean()
        email = cleaned.get("email")
        password = cleaned.get("password")
        if email and password:
            self.user = authenticate(
                self.request, username=email.strip().lower(), password=password
            )
            if self.user is None:
                raise ValidationError("Неверная почта или пароль.")
        return cleaned


class ContactForm(forms.Form):
    SUBJECT_CHOICES = [
        ("Заказ и доставка", "Заказ и доставка"),
        ("Подбор корма", "Подбор корма"),
        ("Сотрудничество", "Сотрудничество"),
        ("Другое", "Другое"),
    ]

    name = forms.CharField(
        max_length=100,
        widget=forms.TextInput(attrs={"placeholder": "Как к вам обращаться", "autocomplete": "name"}),
    )
    email = forms.EmailField(
        widget=forms.EmailInput(attrs={"placeholder": "name@example.ru", "autocomplete": "email"})
    )
    subject = forms.ChoiceField(choices=SUBJECT_CHOICES)
    message = forms.CharField(
        widget=forms.Textarea(
            attrs={
                "placeholder": "Расскажите, чем мы можем помочь.\nЕсли вопрос о заказе — укажите его номер.",
                "rows": 4,
            }
        )
    )
    consent = forms.BooleanField(
        error_messages={"required": "Подтвердите согласие на обработку данных."}
    )
