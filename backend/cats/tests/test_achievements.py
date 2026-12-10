"""Tests for the /api/achievements/ endpoint."""
from http import HTTPStatus

import pytest

from cats.models import Achievement

pytestmark = pytest.mark.django_db

ACHIEVEMENTS_URL = '/api/achievements/'


def test_list_achievements(owner_client, cat):
    response = owner_client.get(ACHIEVEMENTS_URL)

    assert response.status_code == HTTPStatus.OK
    assert [item['achievement_name'] for item in response.data] == [
        'hunter'
    ]


def test_achievements_are_read_only(owner_client, cat):
    achievement = Achievement.objects.get()

    assert owner_client.post(
        ACHIEVEMENTS_URL, {'achievement_name': 'new'}, format='json'
    ).status_code == HTTPStatus.METHOD_NOT_ALLOWED
    assert owner_client.patch(
        f'{ACHIEVEMENTS_URL}{achievement.id}/',
        {'achievement_name': 'renamed'},
        format='json',
    ).status_code == HTTPStatus.METHOD_NOT_ALLOWED
    assert owner_client.delete(
        f'{ACHIEVEMENTS_URL}{achievement.id}/'
    ).status_code == HTTPStatus.METHOD_NOT_ALLOWED
