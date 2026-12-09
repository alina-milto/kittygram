"""Serializers for the cats API."""
import base64
import datetime as dt

import webcolors
from django.core.files.base import ContentFile
from django.db import transaction
from rest_framework import serializers

from .models import Achievement, Cat

MAX_CAT_AGE = 40


class Hex2NameColor(serializers.Field):
    """Convert a hex color like ``#000000`` into its name (``black``)."""

    def to_representation(self, value):
        return value

    def to_internal_value(self, data):
        try:
            data = webcolors.hex_to_name(data)
        except ValueError:
            raise serializers.ValidationError('This color has no name.')
        return data


class AchievementSerializer(serializers.ModelSerializer):
    """Achievement as the frontend expects it: ``id`` and name."""

    achievement_name = serializers.CharField(source='name')

    class Meta:
        model = Achievement
        fields = ('id', 'achievement_name')


class Base64ImageField(serializers.ImageField):
    """Accept an image sent as a base64 string (``data:image/...``)."""

    def to_internal_value(self, data):
        if isinstance(data, str) and data.startswith('data:image'):
            header, image_string = data.split(';base64,')
            extension = header.split('/')[-1]
            data = ContentFile(
                base64.b64decode(image_string), name=f'temp.{extension}'
            )
        return super().to_internal_value(data)


class CatSerializer(serializers.ModelSerializer):
    """Cat with its achievements, age and image."""

    achievements = AchievementSerializer(required=False, many=True)
    color = Hex2NameColor()
    age = serializers.SerializerMethodField()
    image = Base64ImageField(required=False, allow_null=True)
    image_url = serializers.SerializerMethodField(
        'get_image_url',
        read_only=True,
    )

    class Meta:
        model = Cat
        fields = (
            'id', 'name', 'color', 'birth_year', 'achievements',
            'owner', 'age', 'image', 'image_url'
        )
        read_only_fields = ('owner',)

    def get_image_url(self, obj):
        """Return the image URL or ``None`` if the cat has no image."""
        if obj.image:
            return obj.image.url
        return None

    def get_age(self, obj):
        """Return the cat's age in full years."""
        return dt.datetime.now().year - obj.birth_year

    def validate_birth_year(self, value):
        """Reject birth years in the future or too far in the past."""
        current_year = dt.datetime.now().year
        if not current_year - MAX_CAT_AGE <= value <= current_year:
            raise serializers.ValidationError(
                f'Birth year must be between {current_year - MAX_CAT_AGE} '
                f'and {current_year}.'
            )
        return value

    @staticmethod
    def get_achievements(achievements_data):
        """Find existing achievements by name or create new ones."""
        return [
            Achievement.objects.get_or_create(**achievement)[0]
            for achievement in achievements_data
        ]

    @transaction.atomic
    def create(self, validated_data):
        """Create a cat together with its achievements."""
        achievements_data = validated_data.pop('achievements', None)
        cat = Cat.objects.create(**validated_data)
        if achievements_data:
            cat.achievements.set(self.get_achievements(achievements_data))
        return cat

    @transaction.atomic
    def update(self, instance, validated_data):
        """Update a cat; replace achievements only if they were sent."""
        achievements_data = validated_data.pop('achievements', None)
        instance = super().update(instance, validated_data)
        if achievements_data is not None:
            instance.achievements.set(
                self.get_achievements(achievements_data)
            )
        return instance
