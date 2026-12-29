#!/usr/bin/env python3
"""Module for rating Discogs releases on the command-line."""

import os
import sys

import dita.discogs.core as dc
from dita.discogs.artist import Artist
from dita.discogs.artist import Label
from dita.discogs.artist import get_artist_id
from dita.discogs.rating import IGNORED_FORMATS as IGNORED_FORMATS
from dita.discogs.rating import import_rym_ratings as import_rym_ratings
from dita.discogs.rating import is_rateable as is_rateable
from dita.discogs.rating import rate_from_str
from dita.discogs.rating import rate_release


def main():
    if "/release/" in sys.argv[1]:
        rate_release(dc.d_get(dc.get_id_from_url(sys.argv[1])))
    elif "/artist/" in sys.argv[1]:
        Artist(dc.get_id_from_url(sys.argv[1])).rate_all()
    elif "/label/" in sys.argv[1]:
        Label(dc.get_id_from_url(sys.argv[1])).rate_all()
    elif "," in sys.argv[1]:
        rate_from_str(sys.argv[1])
    elif os.path.isfile(sys.argv[1]):
        with open(sys.argv[1], "r", encoding="utf-8") as f:
            for line in f.readlines():
                if "," not in line:
                    break
                rate_from_str(line.strip())

    else:
        if sys.argv[1].isnumeric():
            artist_id = int(sys.argv[1])
        else:  # artist name
            artist_id = get_artist_id(
                " ".join(sys.argv[1:]),
                check_coll=False,
            )

        # rate_releases_of_artist(filter_by_role(discogs.artist.Artist(aid).releases))
        Artist(artist_id).rate_all()


if __name__ == "__main__":
    main()
