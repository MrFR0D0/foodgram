import csv
import os
import random
import re

from django.conf import settings
from django.contrib.auth import get_user_model
from django.core.files import File
from django.core.management.base import BaseCommand

from recipes.models import Ingredient, Recipe, RecipeIngredient, Tag

User = get_user_model()

# Единица из recipes.csv -> (единица справочника, множитель)
UNITS = {
    "гр": ("г", 1),
    "кг": ("г", 1000),
    "л": ("мл", 1000),
    "стол.л.": ("ст. л.", 1),
    "чайн.л.": ("ч. л.", 1),
    "десерт.л.": ("дес. л.", 1),
    "стак.": ("стакан", 1),
    "зубч.": ("зубчик", 1),
    "пак.": ("пакет", 1),
}


# Единица времени из recipes.csv -> количество минут
TIME_UNITS = {"д": 24 * 60, "ч": 60, "мин": 1}


def parse_cooking_time(raw):
    """Переводит строку вида '1 д 2 ч 30 мин' в минуты."""
    return sum(
        int(number) * TIME_UNITS[unit]
        for number, unit in re.findall(r"(\d+)\s*(мин|ч|д)", raw)
    )


def parse_amount(raw):
    """Разбирает строку вида '1.5 л' в целое количество и единицу."""
    match = re.match(r"([\d.,]+)\s*(.*)", raw)
    if not match:
        return 1, raw
    number, unit = match.groups()
    unit, factor = UNITS.get(unit, (unit, 1))
    value = float(number.replace(",", ".")) * factor
    return max(1, int(value + 0.5)), unit


class Command(BaseCommand):
    """Создает рецепты из CSV-файла, назначая случайных авторов."""

    help = "Загрузка рецептов из файла backend/data/recipes.csv"

    def handle(self, *args, **options):
        """Метод-обработчик."""
        recipes_csv_path = os.path.join(
            settings.BASE_DIR, "..", "data", "recipes.csv"
        )

        # --- Проверка наличия необходимых данных ---
        authors = list(User.objects.filter(is_staff=False))
        if not authors:
            self.stdout.write(
                self.style.ERROR(
                    "Нет пользователей для назначения авторами. \
                        Запустите `import_users`!"
                )
            )
            return

        if not Ingredient.objects.exists():
            self.stdout.write(
                self.style.ERROR(
                    "Нет ингредиентов в базе. Запустите `update_ingredients`!"
                )
            )
            return

        # self.stdout.write("Начинаю загрузку рецептов из CSV...")
        created_count = 0
        skipped_count = 0

        try:
            with open(recipes_csv_path, mode="r", encoding="utf-8") as f:
                reader = csv.DictReader(f)
                for row in reader:
                    recipe_name = row.get("title", "").strip()
                    if not recipe_name:
                        continue

                    if Recipe.objects.filter(name=recipe_name).exists():
                        skipped_count += 1
                        continue

                    # --- Создание рецепта ---
                    try:
                        cooking_time = parse_cooking_time(
                            row.get("cook_time", "")
                        )

                        # Создаем рецепт без изображения
                        recipe = Recipe.objects.create(
                            author=random.choice(authors),  # noqa: S311
                            name=recipe_name,
                            text=row.get("description", "").strip(),
                            cooking_time=cooking_time,
                        )

                        # --- Прикрепляем изображение ---
                        image_filename = row.get("image", "").strip()
                        if image_filename:
                            image_path = os.path.join(
                                settings.BASE_DIR,
                                "..",
                                "data",
                                "dishes",
                                image_filename,
                            )
                            if os.path.exists(image_path):
                                with open(image_path, "rb") as img_file:
                                    recipe.image.save(
                                        image_filename,
                                        File(img_file),
                                        save=True,
                                    )
                            else:
                                self.stdout.write(
                                    self.style.WARNING(
                                        f"Файл изображения \
                                            '{image_filename}' не найден. \
                                                Рецепт создан без картинки."
                                    )
                                )

                        # --- Добавление тегов ---
                        tag_data = row.get("tag", "").strip().split(",")
                        if len(tag_data) == 2:
                            tag_name, tag_slug = tag_data
                            tag, _ = Tag.objects.get_or_create(
                                name=tag_name.strip(), slug=tag_slug.strip()
                            )
                            recipe.tags.add(tag)

                        # --- Добавление ингредиентов ---
                        ingredients_str = row.get("ingredients", "")
                        ingredient_entries = re.split(
                            r", (?=[А-ЯЁ])", ingredients_str
                        )
                        for entry in ingredient_entries:
                            parts = [
                                p.strip() for p in entry.rsplit("- ", 1)
                            ]
                            if len(parts) < 2:
                                continue

                            amount, unit = parse_amount(parts[1])
                            ingredient_obj, _ = (
                                Ingredient.objects.get_or_create(
                                    name=parts[0].lower(),
                                    measurement_unit=unit,
                                )
                            )
                            RecipeIngredient.objects.get_or_create(
                                recipe=recipe,
                                ingredient=ingredient_obj,
                                defaults={"amount": amount},
                            )

                        created_count += 1
                        # self.stdout.write(self.style.SUCCESS(f"Рецепт \
                        #     '{recipe_name}' успешно создан."))

                    except Exception as e:
                        self.stdout.write(
                            self.style.ERROR(
                                f"Ошибка при создании рецепта \
                                    '{recipe_name}': {e}!"
                            )
                        )

        except FileNotFoundError:
            self.stdout.write(
                self.style.ERROR(f"Файл не найден: {recipes_csv_path}!")
            )
            return

        # self.stdout.write("\n--- Статистика ---")
        # self.stdout.write(self.style.SUCCESS(f"Создано новых рецептов: \
        #     {created_count}"))
        # self.stdout.write(self.style.WARNING(f"Пропущено (уже существуют): \
        #     {skipped_count}"))
        self.stdout.write(self.style.SUCCESS("Загрузка рецептов завершена."))
