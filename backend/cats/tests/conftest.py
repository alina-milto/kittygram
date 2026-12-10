"""Shared fixtures for the cats API tests."""
import base64
import io

import pytest
from django.contrib.auth import get_user_model
from PIL import Image
from rest_framework.test import APIClient

from cats.models import Achievement, Cat

User = get_user_model()


@pytest.fixture(autouse=True)
def media_root(settings, tmp_path):
    """Save uploaded images to a temporary folder."""
    settings.MEDIA_ROOT = tmp_path


@pytest.fixture
def owner():
    return User.objects.create_user(username='owner', password='pass')


@pytest.fixture
def another_user():
    return User.objects.create_user(username='another', password='pass')


@pytest.fixture
def anon_client():
    return APIClient()


@pytest.fixture
def owner_client(owner):
    client = APIClient()
    client.force_authenticate(owner)
    return client


@pytest.fixture
def another_client(another_user):
    client = APIClient()
    client.force_authenticate(another_user)
    return client


@pytest.fixture
def cat(owner):
    cat = Cat.objects.create(
        name='Tom', color='black', birth_year=2020, owner=owner
    )
    cat.achievements.add(Achievement.objects.create(name='hunter'))
    return cat


@pytest.fixture
def cat_payload():
    return {
        'name': 'Murka',
        'color': '#000000',
        'birth_year': 2021,
        'achievements': [
            {'achievement_name': 'hunter'},
            {'achievement_name': 'sleeper'},
        ],
    }


@pytest.fixture
def base64_image():
    """A tiny PNG image encoded the way the frontend sends it."""
    buffer = io.BytesIO()
    Image.new('RGB', (1, 1)).save(buffer, format='PNG')
    encoded = base64.b64encode(buffer.getvalue()).decode()
    return f'data:image/png;base64,{encoded}'
