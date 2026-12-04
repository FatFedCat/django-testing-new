from http import HTTPStatus

import pytest
from django.urls import reverse
from pytest_django.asserts import assertFormError, assertRedirects

from news.forms import BAD_WORDS, WARNING
from news.models import Comment


pytestmark = pytest.mark.django_db


def test_anonymous_cannot_create_comment(
    client, detail_url, login_url, comment_data,
):
    expected_url = f'{login_url}?next={detail_url}'
    initial_count = Comment.objects.count()

    response = client.post(detail_url, data=comment_data)

    assertRedirects(response, expected_url, fetch_redirect_response=False)
    assert Comment.objects.count() == initial_count


@pytest.mark.usefixtures('comment')
def test_authenticated_user_creates_comment(
    author_client, author, news, detail_url, comment_data,
):
    expected_url = f'{detail_url}#comments'
    existing_ids = set(Comment.objects.values_list('pk', flat=True))

    response = author_client.post(detail_url, data=comment_data)

    assertRedirects(response, expected_url, fetch_redirect_response=False)
    assert Comment.objects.count() == len(existing_ids) + 1
    saved_comment = Comment.objects.exclude(pk__in=existing_ids).get()
    assert saved_comment.text == comment_data['text']
    assert saved_comment.author == author
    assert saved_comment.news == news


@pytest.mark.parametrize('bad_word', BAD_WORDS)
def test_authenticated_user_cannot_create_comment_with_stop_word(
    author_client, detail_url, bad_word,
):
    data = {'text': f'Вот это {bad_word}!'}
    initial_count = Comment.objects.count()

    response = author_client.post(detail_url, data=data)

    assert response.status_code == HTTPStatus.OK
    assertFormError(response.context['form'], 'text', WARNING)
    assert Comment.objects.count() == initial_count


def test_author_can_edit_comment(
    author_client, comment, detail_url, comment_data,
):
    url = reverse('news:edit', args=(comment.pk,))
    expected_url = f'{detail_url}#comments'

    response = author_client.post(url, data=comment_data)

    assertRedirects(response, expected_url, fetch_redirect_response=False)
    updated_comment = Comment.objects.get(pk=comment.pk)
    assert updated_comment.text == comment_data['text']
    assert updated_comment.author_id == comment.author_id
    assert updated_comment.news_id == comment.news_id


def test_author_can_delete_comment(author_client, comment, detail_url):
    url = reverse('news:delete', args=(comment.pk,))
    expected_url = f'{detail_url}#comments'

    response = author_client.post(url)

    assertRedirects(response, expected_url, fetch_redirect_response=False)
    assert not Comment.objects.filter(pk=comment.pk).exists()


def test_other_user_cannot_edit_comment(
    other_client, comment, comment_data,
):
    url = reverse('news:edit', args=(comment.pk,))
    initial_count = Comment.objects.count()

    response = other_client.post(url, data=comment_data)

    assert response.status_code == HTTPStatus.NOT_FOUND
    assert Comment.objects.count() == initial_count
    assert_comment_unchanged(comment)


def test_other_user_cannot_delete_comment(other_client, comment):
    url = reverse('news:delete', args=(comment.pk,))

    response = other_client.post(url)

    assert response.status_code == HTTPStatus.NOT_FOUND
    assert_comment_unchanged(comment)


def assert_comment_unchanged(comment):
    saved_comment = Comment.objects.filter(pk=comment.pk).first()
    assert saved_comment is not None
    assert saved_comment.text == comment.text
    assert saved_comment.author_id == comment.author_id
    assert saved_comment.news_id == comment.news_id
    assert saved_comment.created == comment.created
