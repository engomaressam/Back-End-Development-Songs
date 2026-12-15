# Back-End-Development-Songs

[![tests](https://github.com/engomaressam/Back-End-Development-Songs/actions/workflows/tests.yml/badge.svg)](https://github.com/engomaressam/Back-End-Development-Songs/actions/workflows/tests.yml)

A Flask and MongoDB REST service that keeps a band's song lyrics. It is one of three services of the band website
I built for the capstone of IBM's Back-End Development Professional Certificate:

| Service | What it does | Deployed to (in the course lab) |
|---|---|---|
| [Get Pictures](https://github.com/engomaressam/Back-End-Development-Pictures) | pictures of past concerts, Flask | IBM Code Engine |
| **Get Songs** (this repository) | song lyrics, Flask + MongoDB | Red Hat OpenShift |
| [Main site](https://github.com/engomaressam/Back-end-Development-Capstone) | the Django website that shows both | Kubernetes |

The main site's repository has a Docker Compose file that runs all three on one machine.

## Environment Setup

- Repository created from the provided template.
- Environment initialized using `bin/setup.sh`.
- Python version: 3.9.x
- Virtual environment: backend-songs-venv

## About

The **Get Songs** microservice of a band website, written in Flask with PyMongo for the IBM Back-end
Application Development capstone. It keeps the lyrics of the band's most popular songs in MongoDB
(the `songs` collection of the `songs` database, loaded from `backend/data/songs.json` at start-up)
and serves them as a RESTful API. It is later deployed to Red Hat OpenShift next to a `mongo` pod.

| Action | Method | Return code | Body | URL endpoint |
|---|---|---|---|---|
| Health | GET | 200 OK | `{"status": "OK"}` | `/health` |
| Count | GET | 200 OK | `{"count": n}` | `/count` |
| List | GET | 200 OK | `{"songs": [...]}` | `/song` |
| Read | GET | 200 OK, or 404 | one song | `/song/{id}` |
| Create | POST | 201 CREATED, or 302 if the id exists | `{"inserted id": ...}` | `/song` |
| Update | PUT | 201 with the song, 200 if nothing changed, or 404 | the updated song | `/song/{id}` |
| Delete | DELETE | 204 NO CONTENT, or 404 | empty | `/song/{id}` |

At each start the service drops the collection and reloads the 20 sample songs, which come with IBM's template
(placeholder titles and lyrics).

## Run

```bash
docker run -d --name mongo -p 27017:27017 mongo:7
MONGODB_SERVICE=localhost FLASK_APP=app flask run --debugger --reload    # http://127.0.0.1:5000
curl -X GET -i -w '\n' localhost:5000/health
```

`MONGODB_USERNAME` and `MONGODB_PASSWORD` are optional: without them the service connects to
`mongodb://$MONGODB_SERVICE` (as on OpenShift, where only `MONGODB_SERVICE` is set). The pinned Flask is 2.1.2,
which has no `--app` option, so the app is named with `FLASK_APP`.

Or in Docker, on port 8080 as on OpenShift:

```bash
docker network create songs-net
docker run -d --name songs-mongo --network songs-net mongo:7
docker build -t songs .
docker run -p 8080:8080 --network songs-net -e MONGODB_SERVICE=songs-mongo songs
```

## Test

```bash
MONGODB_SERVICE=localhost pytest     # 10 tests in tests/test_api.py, against the MongoDB started above
```

The tests cover every endpoint, including the 404, 302 and 400 answers; the songs they create use id 9001 and are
removed afterwards. GitHub Actions runs them on Python 3.9 against a MongoDB 7 service at each push, then builds the
image, starts it next to MongoDB and calls the API (`.github/workflows/tests.yml`).

## License

Apache-2.0 (`LICENSE`), the licence of IBM Developer Skills Network's starter template.
