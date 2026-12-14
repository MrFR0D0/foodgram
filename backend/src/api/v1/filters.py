import django_filters

from recipes.models import Ingredient, Recipe


class IngredientFilter(django_filters.FilterSet):
    """Фильтр для ингредиентов."""

    name = django_filters.CharFilter(
        field_name="name", lookup_expr="istartswith"
    )

    class Meta:
        model = Ingredient
        fields = ["name"]


class RecipeFilter(django_filters.FilterSet):
    """Фильтр для рецептов."""

    tags = django_filters.CharFilter(method="filter_tags")
    is_favorited = django_filters.NumberFilter(method="get_is_favorited")
    is_in_shopping_cart = django_filters.NumberFilter(
        method="get_is_in_shopping_cart"
    )
    author = django_filters.AllValuesMultipleFilter(field_name="author__id")

    class Meta:
        model = Recipe
        fields = ("tags", "author", "is_favorited", "is_in_shopping_cart")

    def filter_tags(self, queryset, name, value):
        """Фильтрация по тегам: ?tags=a&tags=b или ?tags=a,b."""
        slugs = [
            slug
            for item in self.data.getlist(name)
            for slug in item.split(",")
            if slug
        ]
        if not slugs:
            return queryset
        return queryset.filter(tags__slug__in=slugs).distinct()

    def get_is_favorited(self, queryset, name, value):
        """Фильтрация избранных рецептов."""
        if self.request.user.is_authenticated and value:
            return queryset.filter(favorite__user=self.request.user)
        return queryset

    def get_is_in_shopping_cart(self, queryset, name, value):
        """Фильтрация рецептов из списка покупок."""
        if self.request.user.is_authenticated and value:
            return queryset.filter(shopping_cart__user=self.request.user)
        return queryset
