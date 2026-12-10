"""Tests for the /api/cats/ endpoint."""
import datetime as dt
from http import HTTPStatus
from unittest import mock

import pytest

from cats.models import Achievement, Cat

pytestmark = pytest.mark.django_db

CATS_URL = '/api/cats/'


def detail_url(cat):
    return f'{CATS_URL}{cat.id}/'


def test_anonymous_user_cannot_see_cats(anon_client, cat):
    response = anon_client.get(CATS_URL)
    assert response.status_code == HTTPStatus.UNAUTHORIZED


def test_list_is_paginated(owner_client, cat):
    response = owner_client.get(CATS_URL)
    assert response.status_code == HTTPStatus.OK
    assert response.data['count'] == 1
    assert response.data['results'][0]['name'] == cat.name


def test_create_cat(owner_client, owner, cat_payload):
    response = owner_client.post(CATS_URL, cat_payload, format='json')

    assert response.status_code == HTTPStatus.CREATED
    cat = Cat.objects.get(id=response.data['id'])
    assert cat.owner == owner
    assert cat.color == 'black'
    assert set(cat.achievements.values_list('name', flat=True)) == {
        'hunter', 'sleeper'
    }
    assert response.data['age'] == dt.date.today().year - 2021


def test_create_cat_reuses_existing_achievement(owner_client, cat,
                                                cat_payload):
    owner_client.post(CATS_URL, cat_payload, format='json')
    assert Achievement.objects.filter(name='hunter').count() == 1


def test_create_cat_with_image(owner_client, cat_payload, base64_image):
    cat_payload['image'] = base64_image
    response = owner_client.post(CATS_URL, cat_payload, format='json')

    assert response.status_code == HTTPStatus.CREATED
    assert response.data['image_url'].startswith('/media/cats/images/')


def test_owner_cannot_be_set_by_client(owner_client, owner, another_user,
                                       cat_payload):
    cat_payload['owner'] = another_user.id
    response = owner_client.post(CATS_URL, cat_payload, format='json')
    assert Cat.objects.get(id=response.data['id']).owner == owner


def test_unknown_color_is_rejected(owner_client, cat_payload):
    cat_payload['color'] = '#123456'
    response = owner_client.post(CATS_URL, cat_payload, format='json')

    assert response.status_code == HTTPStatus.BAD_REQUEST
    assert 'color' in response.data


@pytest.mark.parametrize('years_ago', [-1, 41])
def test_impossible_birth_year_is_rejected(owner_client, cat_payload,
                                           years_ago):
    cat_payload['birth_year'] = dt.date.today().year - years_ago
    response = owner_client.post(CATS_URL, cat_payload, format='json')

    assert response.status_code == HTTPStatus.BAD_REQUEST
    assert 'birth_year' in response.data


def test_cat_born_this_year_is_accepted(owner_client, cat_payload):
    cat_payload['birth_year'] = dt.date.today().year
    response = owner_client.post(CATS_URL, cat_payload, format='json')
    assert response.status_code == HTTPStatus.CREATED


def test_cat_is_not_saved_if_achievements_fail(owner_client, cat_payload):
    """Creating a cat is atomic: no half-saved cat after an error."""
    with mock.patch.object(
        Achievement.objects, 'get_or_create', side_effect=RuntimeError
    ):
        with pytest.raises(RuntimeError):
            owner_client.post(CATS_URL, cat_payload, format='json')

    assert not Cat.objects.exists()


def test_partial_update_keeps_achievements(owner_client, cat):
    response = owner_client.patch(
        detail_url(cat), {'name': 'Tommy'}, format='json'
    )

    assert response.status_code == HTTPStatus.OK
    cat.refresh_from_db()
    assert cat.name == 'Tommy'
    assert list(cat.achievements.values_list('name', flat=True)) == [
        'hunter'
    ]


def test_update_replaces_achievements(owner_client, cat):
    response = owner_client.patch(
        detail_url(cat),
        {'achievements': [{'achievement_name': 'climber'}]},
        format='json',
    )

    assert response.status_code == HTTPStatus.OK
    assert list(cat.achievements.values_list('name', flat=True)) == [
        'climber'
    ]


def test_another_user_can_view_cat(another_client, cat):
    response = another_client.get(detail_url(cat))
    assert response.status_code == HTTPStatus.OK


def test_another_user_cannot_change_cat(another_client, cat):
    response = another_client.patch(
        detail_url(cat), {'name': 'Stolen'}, format='json'
    )

    assert response.status_code == HTTPStatus.FORBIDDEN
    cat.refresh_from_db()
    assert cat.name == 'Tom'


def test_another_user_cannot_delete_cat(another_client, cat):
    response = another_client.delete(detail_url(cat))

    assert response.status_code == HTTPStatus.FORBIDDEN
    assert Cat.objects.filter(id=cat.id).exists()


def test_owner_can_delete_cat(owner_client, cat):
    response = owner_client.delete(detail_url(cat))

    assert response.status_code == HTTPStatus.NO_CONTENT
    assert not Cat.objects.filter(id=cat.id).exists()


def test_list_query_count_does_not_grow(owner_client, owner,
                                        django_assert_max_num_queries):
    """Achievements are loaded in one query, not one per cat (no N+1)."""
    achievement = Achievement.objects.create(name='hunter')
    for number in range(5):
        cat = Cat.objects.create(
            name=f'Cat {number}', color='black', birth_year=2020,
            owner=owner,
        )
        cat.achievements.add(achievement)

    with django_assert_max_num_queries(3):
        owner_client.get(CATS_URL)
