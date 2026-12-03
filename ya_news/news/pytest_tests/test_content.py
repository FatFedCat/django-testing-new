import pytest

from news.forms import CommentForm


pytestmark = pytest.mark.django_db
EXPECTED_NEWS_LIMIT = 10


def test_home_shows_ten_news_items(client, home_url, news_list):
    response = client.get(home_url)

    assert response.context['object_list'].count() == EXPECTED_NEWS_LIMIT


def test_home_shows_newest_news_first(client, home_url, news_list):
    expected_dates = sorted((item.date for item in news_list), reverse=True)

    response = client.get(home_url)

    dates = [item.date for item in response.context['object_list']]
    assert dates == expected_dates[:EXPECTED_NEWS_LIMIT]


def test_news_detail_shows_oldest_comments_first(client, detail_url, comments):
    expected_dates = sorted(comment.created for comment in comments)

    response = client.get(detail_url)

    displayed_comments = response.context['news'].comment_set.all()
    dates = [comment.created for comment in displayed_comments]
    assert dates == expected_dates


def test_anonymous_does_not_get_comment_form(client, detail_url):
    response = client.get(detail_url)

    assert 'form' not in response.context


def test_authenticated_user_gets_comment_form(author_client, detail_url):
    response = author_client.get(detail_url)

    assert isinstance(response.context['form'], CommentForm)
