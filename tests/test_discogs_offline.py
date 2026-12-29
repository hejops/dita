"""Exercise the imports used by the command-line tools without calling Discogs."""

import io
from unittest.mock import MagicMock
from unittest.mock import Mock

import pandas as pd

from dita.discogs import core
from dita.discogs import rate
from dita.discogs import rating
from dita.discogs import release
from dita.tag import tagger


def test_track_credits():
    track = {
        "position": "1",
        "type_": "track",
        "title": "Example",
        "duration": "1:23",
        "extraartists": [{"role": "Composed By", "name": "A"}],
    }
    album = {"tracklist": [track], "genres": ["Classical"]}
    assert release.get_artists(album, 1) == ["A"]


def test_primary_url(monkeypatch):
    monkeypatch.setattr(core, "d_get", lambda url: {"main_release_url": "/releases/23"})
    assert (
        release.get_primary_url(pd.Series({"master_url": "/masters/1"}))
        == "/releases/23"
    )


def test_clipboard_master(monkeypatch):
    popen = MagicMock()
    popen.return_value.__enter__.return_value.stdout = io.BytesIO(b"[m1]")
    monkeypatch.setattr(tagger.sp, "Popen", popen)
    fetch = Mock(return_value={"main_release_url": "/releases/23"})
    monkeypatch.setattr(tagger, "d_get", fetch)
    assert tagger.get_clipboard() == "23"
    fetch.assert_called_once_with("/masters/1")


def test_rate_artist(monkeypatch):
    album = {"id": 7, "year": 2020, "formats": [{"name": "CD"}]}
    listing = {"pagination": {"items": 1}, "releases": [album]}
    fetch = Mock(side_effect=[listing, album])
    submit = Mock(return_value=1)
    monkeypatch.setattr("sys.argv", ["discogs_rate", "42"])
    monkeypatch.setattr(core, "d_get", fetch)
    monkeypatch.setattr(rating, "rate_release", submit)
    rate.main()
    assert fetch.call_args_list[0].args[0].startswith("/artists/42/releases?")
    submit.assert_called_once_with(album)
