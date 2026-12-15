"""API tests for the Get Songs service.

They need a MongoDB server named in MONGODB_SERVICE: importing the service loads backend/data/songs.json into the
songs collection of the songs database.
"""

import pytest

from backend.routes import db

NEW_ID = 9001


@pytest.fixture()
def new_song():
    db.songs.delete_many({"id": NEW_ID})
    yield {"id": NEW_ID, "title": "a test song", "lyrics": "la la la"}
    db.songs.delete_many({"id": NEW_ID})


def test_health(client):
    res = client.get("/health")
    assert res.status_code == 200
    assert res.json == {"status": "OK"}


def test_count(client):
    res = client.get("/count")
    assert res.status_code == 200
    assert res.json["count"] == db.songs.count_documents({}) > 0


def test_get_songs(client):
    res = client.get("/song")
    assert res.status_code == 200
    songs = res.json["songs"]
    assert len(songs) == db.songs.count_documents({})
    assert {"id", "title", "lyrics"} <= set(songs[0])


def test_get_song_by_id(client):
    res = client.get("/song/1")
    assert res.status_code == 200
    assert res.json["id"] == 1


def test_get_missing_song(client):
    assert client.get("/song/999999").status_code == 404


def test_create_song_and_duplicate(client, new_song):
    res = client.post("/song", json=new_song)
    assert res.status_code == 201
    assert "$oid" in res.json["inserted id"]
    assert client.post("/song", json=new_song).status_code == 302


def test_create_song_without_id(client):
    assert client.post("/song", json={"title": "no id"}).status_code == 400


def test_update_song(client, new_song):
    client.post("/song", json=new_song)
    res = client.put(f"/song/{NEW_ID}", json={"title": "a new title"})
    assert res.status_code == 201
    assert res.json["title"] == "a new title"
    # The same update again changes nothing.
    assert client.put(f"/song/{NEW_ID}", json={"title": "a new title"}).status_code == 200


def test_update_missing_song(client):
    assert client.put("/song/999999", json={"title": "x"}).status_code == 404


def test_delete_song(client, new_song):
    client.post("/song", json=new_song)
    assert client.delete(f"/song/{NEW_ID}").status_code == 204
    assert client.delete(f"/song/{NEW_ID}").status_code == 404
