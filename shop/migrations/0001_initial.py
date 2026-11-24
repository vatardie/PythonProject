from django.db import migrations, models


class Migration(migrations.Migration):

    initial = True

    dependencies = [
    ]

    operations = [
        migrations.CreateModel(
            name='ContactMessage',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('name', models.CharField(max_length=100, verbose_name='Имя')),
                ('email', models.EmailField(max_length=254, verbose_name='Почта')),
                ('subject', models.CharField(max_length=120, verbose_name='Тема')),
                ('message', models.TextField(verbose_name='Сообщение')),
                ('created_at', models.DateTimeField(auto_now_add=True, verbose_name='Отправлено')),
                ('is_processed', models.BooleanField(default=False, verbose_name='Обработано')),
            ],
            options={
                'verbose_name': 'Сообщение',
                'verbose_name_plural': 'Сообщения',
                'ordering': ['-created_at'],
            },
        ),
        migrations.CreateModel(
            name='Product',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('name', models.CharField(max_length=120, verbose_name='Название')),
                ('slug', models.SlugField(max_length=140, unique=True, verbose_name='Слаг')),
                ('subtitle', models.CharField(max_length=160, verbose_name='Подзаголовок')),
                ('subtitle_short', models.CharField(blank=True, max_length=160, verbose_name='Короткий подзаголовок')),
                ('description', models.TextField(blank=True, verbose_name='Описание')),
                ('pet', models.CharField(choices=[('dog', 'Для собак'), ('cat', 'Для кошек')], max_length=8, verbose_name='Для кого')),
                ('age', models.CharField(choices=[('puppy', 'Щенки и котята'), ('adult', 'Взрослые'), ('senior', 'Пожилые')], default='adult', max_length=12, verbose_name='Возраст')),
                ('ingredient', models.CharField(choices=[('turkey', 'Индейка'), ('salmon', 'Лосось'), ('lamb', 'Ягнёнок')], max_length=12, verbose_name='Основной ингредиент')),
                ('weight', models.CharField(max_length=20, verbose_name='Вес')),
                ('price', models.PositiveIntegerField(verbose_name='Цена, ₽')),
                ('old_price', models.PositiveIntegerField(blank=True, null=True, verbose_name='Старая цена, ₽')),
                ('badge', models.CharField(blank=True, max_length=30, verbose_name='Метка')),
                ('pack_theme', models.CharField(choices=[('yellow', 'Жёлтая'), ('dark', 'Тёмная'), ('sand', 'Песочная')], default='yellow', max_length=10, verbose_name='Цвет упаковки')),
                ('flavor', models.CharField(max_length=30, verbose_name='Вкус на упаковке')),
                ('meat_percent', models.PositiveSmallIntegerField(default=65, verbose_name='Процент мяса')),
                ('is_hit', models.BooleanField(default=False, verbose_name='Хит продаж')),
                ('is_new', models.BooleanField(default=False, verbose_name='Новинка')),
                ('featured_order', models.PositiveSmallIntegerField(default=0, verbose_name='Порядок на главной')),
                ('popularity', models.PositiveIntegerField(default=0, verbose_name='Популярность')),
                ('created_at', models.DateTimeField(auto_now_add=True, verbose_name='Добавлен')),
            ],
            options={
                'verbose_name': 'Товар',
                'verbose_name_plural': 'Товары',
                'ordering': ['featured_order', 'id'],
            },
        ),
    ]
