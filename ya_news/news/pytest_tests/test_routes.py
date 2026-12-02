from http import HTTPStatus

import pytest
from django.contrib.auth import SESSION_KEY
from django.urls import reverse


@pytest.mark.parametrize(
    'route_name', ('news:home', 'news:detail', 'users:login', 'users:signup'),
)
def test_anonymous_can_open_public_page(client, news, route_name):
    args = (news.pk,) if route_name == 'news:detail' else ()
    url = reverse(route_name, args=args)

    response = client.get(url)

    assert response.status_code == HTTPStatus.OK


def test_author_can_open_comment_page(author_client, comment_url):
    response = author_client.get(comment_url)

    assert response.status_code == HTTPStatus.OK


def test_other_user_gets_404_on_comment_page(other_client, comment_url):
    response = other_client.get(comment_url)

    assert response.status_code == HTTPStatus.NOT_FOUND


def test_anonymous_is_redirected_from_comment_page(
    client, comment_url, login_url,
):
    expected_url = f'{login_url}?next={comment_url}'

    response = client.get(comment_url)

    assert response.status_code == HTTPStatus.FOUND
    assert response.url == expected_url


def test_authenticated_user_logs_out_on_post(author_client):
    url = reverse('users:logout')
    assert SESSION_KEY in author_client.session

    response = author_client.post(url)

    assert response.status_code == HTTPStatus.OK
    assert SESSION_KEY not in author_client.session
