from datetime import date, datetime, timedelta, timezone

import pytest
from django.test import Client
from django.urls import reverse

from news.models import Comment, News


@pytest.fixture
def author(db, django_user_model):
    return django_user_model.objects.create_user(username='author')


@pytest.fixture
def other_user(db, django_user_model):
    return django_user_model.objects.create_user(username='other-user')


@pytest.fixture
def author_client(db, author):
    client = Client()
    client.force_login(author)
    return client


@pytest.fixture
def other_client(db, other_user):
    client = Client()
    client.force_login(other_user)
    return client


@pytest.fixture
def news(db):
    return News.objects.create(title='Новость', text='Текст новости')


@pytest.fixture
def comment(db, news, author):
    return Comment.objects.create(
        news=news,
        author=author,
        text='Исходный комментарий',
    )


@pytest.fixture
def news_list(db):
    first_date = date(2025, 1, 1)
    return News.objects.bulk_create([
        News(
            title=f'Новость {day}',
            text='Текст новости',
            date=first_date + timedelta(days=day),
        )
        for day in (4, 0, 10, 2, 8, 7, 1, 5, 9, 3, 6)
    ])


@pytest.fixture
def comments(db, news, author):
    first_time = datetime(2025, 1, 1, tzinfo=timezone.utc)
    records = []
    for hour in (2, 0, 1):
        record = Comment.objects.create(
            news=news,
            author=author,
            text=f'Комментарий {hour}',
        )
        record.created = first_time + timedelta(hours=hour)
        record.save(update_fields=('created',))
        records.append(record)
    return records


@pytest.fixture
def home_url():
    return reverse('news:home')


@pytest.fixture
def detail_url(news):
    return reverse('news:detail', args=(news.pk,))


@pytest.fixture
def login_url():
    return reverse('users:login')


@pytest.fixture(params=('news:edit', 'news:delete'), ids=('edit', 'delete'))
def comment_url(request, comment):
    return reverse(request.param, args=(comment.pk,))


@pytest.fixture
def comment_data():
    return {'text': 'Новый комментарий'}
