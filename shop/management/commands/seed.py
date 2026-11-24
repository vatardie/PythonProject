from django.core.management.base import BaseCommand

from shop.models import Product

PRODUCTS = [
    {
        "name": "Индейка и овощи",
        "slug": "turkey-vegetables",
        "subtitle": "Для взрослых собак · 2 кг",
        "subtitle_short": "Для взрослых собак · 2 кг",
        "description": "Мясо индейки — первый ингредиент. Сбалансированный рацион с овощами "
        "для взрослых собак: поддерживает пищеварение, мышцы и здоровую шерсть.",
        "pet": "dog",
        "age": "adult",
        "ingredient": "turkey",
        "weight": "2 кг",
        "price": 1490,
        "old_price": 1790,
        "badge": "ХИТ",
        "pack_theme": "yellow",
        "flavor": "ИНДЕЙКА",
        "meat_percent": 65,
        "is_hit": True,
        "is_new": False,
        "featured_order": 1,
        "popularity": 100,
    },
    {
        "name": "Лосось и рис",
        "slug": "salmon-rice",
        "subtitle": "Для взрослых кошек · 1,5 кг",
        "subtitle_short": "Для взрослых кошек · 1,5 кг",
        "description": "Лосось и рис — классика для взрослых кошек. Омега-3 для блестящей шерсти, "
        "рис для мягкого пищеварения и энергии на весь день.",
        "pet": "cat",
        "age": "adult",
        "ingredient": "salmon",
        "weight": "1,5 кг",
        "price": 1690,
        "old_price": None,
        "badge": "ДЛЯ КОШЕК",
        "pack_theme": "dark",
        "flavor": "ЛОСОСЬ",
        "meat_percent": 65,
        "is_hit": False,
        "is_new": False,
        "featured_order": 2,
        "popularity": 90,
    },
    {
        "name": "Ягнёнок и батат",
        "slug": "lamb-sweet-potato",
        "subtitle": "Для собак с чувствительным ЖКТ · 2 кг",
        "subtitle_short": "Для чувствительного ЖКТ · 2 кг",
        "description": "Ягнёнок и батат для собак с чувствительным пищеварением. Один источник белка, "
        "легкоусвояемые углеводы и никаких лишних добавок.",
        "pet": "dog",
        "age": "adult",
        "ingredient": "lamb",
        "weight": "2 кг",
        "price": 1890,
        "old_price": None,
        "badge": "НОВИНКА",
        "pack_theme": "sand",
        "flavor": "ЯГНЁНОК",
        "meat_percent": 65,
        "is_hit": False,
        "is_new": True,
        "featured_order": 3,
        "popularity": 80,
    },
    {
        "name": "Индейка для щенков",
        "slug": "turkey-puppies",
        "subtitle": "Для щенков всех пород · 2 кг",
        "subtitle_short": "Для щенков всех пород · 2 кг",
        "description": "Мелкие гранулы и много животного белка — для роста, иммунитета и правильного "
        "развития щенков всех пород.",
        "pet": "dog",
        "age": "puppy",
        "ingredient": "turkey",
        "weight": "2 кг",
        "price": 1390,
        "old_price": None,
        "badge": "ДЛЯ ЩЕНКОВ",
        "pack_theme": "yellow",
        "flavor": "ИНДЕЙКА",
        "meat_percent": 65,
        "is_hit": False,
        "is_new": False,
        "featured_order": 0,
        "popularity": 70,
    },
    {
        "name": "Лосось для кошек",
        "slug": "salmon-cats",
        "subtitle": "Для стерилизованных кошек · 1,5 кг",
        "subtitle_short": "Для стерилизованных кошек · 1,5 кг",
        "description": "Сбалансированный рацион для стерилизованных кошек: помогает поддерживать "
        "форму, заботится о почках и мочевыводящей системе.",
        "pet": "cat",
        "age": "adult",
        "ingredient": "salmon",
        "weight": "1,5 кг",
        "price": 1790,
        "old_price": None,
        "badge": "БАЛАНС",
        "pack_theme": "dark",
        "flavor": "ЛОСОСЬ",
        "meat_percent": 65,
        "is_hit": False,
        "is_new": False,
        "featured_order": 0,
        "popularity": 60,
    },
    {
        "name": "Ягнёнок для собак",
        "slug": "lamb-large-breeds",
        "subtitle": "Для крупных пород · 3 кг",
        "subtitle_short": "Для крупных пород · 3 кг",
        "description": "Крупные гранулы и повышенная порция белка — для крупных пород с активным "
        "образом жизни. Ягнёнок легко усваивается.",
        "pet": "dog",
        "age": "adult",
        "ingredient": "lamb",
        "weight": "3 кг",
        "price": 2290,
        "old_price": None,
        "badge": "КРУПНЫЕ ПОРОДЫ",
        "pack_theme": "sand",
        "flavor": "ЯГНЁНОК",
        "meat_percent": 65,
        "is_hit": False,
        "is_new": False,
        "featured_order": 0,
        "popularity": 50,
    },
]


class Command(BaseCommand):
    help = "Заполняет базу товарами из макета"

    def handle(self, *args, **options):
        created_count = 0
        updated_count = 0
        for data in PRODUCTS:
            slug = data["slug"]
            _, created = Product.objects.update_or_create(slug=slug, defaults=data)
            created_count += int(created)
            updated_count += int(not created)
        self.stdout.write(
            self.style.SUCCESS(
                f"Готово: создано {created_count}, обновлено {updated_count} товаров."
            )
        )
