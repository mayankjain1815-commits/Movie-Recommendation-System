import os
import sys
from urllib.error import HTTPError, URLError

REPO_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, REPO_ROOT)
os.chdir(REPO_ROOT)

import app  # noqa: E402


FORM_DATA = {
    'title': 'Avatar',
    'cast_ids': '[1,2]',
    'cast_names': '["Actor One","Actor Two"]',
    'cast_chars': '["Role One","Role Two"]',
    'cast_bdays': '["January 1 1970","January 1 1970"]',
    'cast_bios': '["Bio one","Bio two"]',
    'cast_places': '["Place one","Place two"]',
    'cast_profiles': '["http://example.com/1","http://example.com/2"]',
    'imdb_id': 'tt0499549',
    'poster': 'http://example.com/poster',
    'genres': 'Action',
    'overview': 'Overview',
    'rating': '7.9',
    'vote_count': '1000',
    'release_date': '2009-12-16',
    'runtime': '162 min',
    'status': 'Released',
    'rec_movies': '["a","b"]',
    'rec_posters': '["http://example.com/a","http://example.com/b"]',
}


def _post_recommend():
    with app.app.test_client() as client:
        return client.post('/recommend', data=FORM_DATA)


def test_recommend_survives_imdb_forbidden(monkeypatch):
    def forbidden(*args, **kwargs):
        raise HTTPError(
            'https://www.imdb.com/title/tt0499549/reviews',
            403,
            'Forbidden',
            {},
            None,
        )

    monkeypatch.setattr(app.urllib.request, 'urlopen', forbidden)
    response = _post_recommend()
    assert response.status_code == 200
    assert b'Avatar' in response.data


def test_recommend_survives_imdb_unreachable(monkeypatch):
    def unreachable(*args, **kwargs):
        raise URLError('network is unreachable')

    monkeypatch.setattr(app.urllib.request, 'urlopen', unreachable)
    response = _post_recommend()
    assert response.status_code == 200
    assert b'Avatar' in response.data
