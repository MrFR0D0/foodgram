import json
import os
from csv import reader

from django.conf import settings
from django.core.management.base import BaseCommand

from recipes.models import Ingredient, Tag


class Command(BaseCommand):
    """Загружает списки ингредиентов и тегов из файлов в базу данных."""

    help = "Загрузка данных из CSV-файлов в базу данных"

    def handle(self, *args, **options):
        """Загрузка ingredients.json и tags.csv в БД."""
        ingredients_file_path = os.path.join(
            settings.BASE_DIR, "..", "data", "ingredients.json"
        )
        with open(ingredients_file_path, encoding="utf-8") as json_file:
            for item in json.load(json_file):
                Ingredient.objects.get_or_create(
                    name=item["name"].strip(),
                    measurement_unit=item["measurement_unit"].strip(),
                )
        self.stdout.write(self.style.SUCCESS("Список ингредиентов загружен."))

        tags_file_path = os.path.join(
            settings.BASE_DIR, "..", "data", "tags.csv"
        )
        with open(tags_file_path, encoding="utf-8") as csv_file:
            csv_reader = reader(csv_file)
            for row in csv_reader:
                Tag.objects.update_or_create(
                    name=row[0].strip(), slug=row[1].strip()
                )
        self.stdout.write(self.style.SUCCESS("Список тегов загружен."))
