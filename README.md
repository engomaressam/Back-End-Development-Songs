# Back-End-Development-Songs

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

## Run

```bash
MONGODB_SERVICE=localhost MONGODB_USERNAME=root MONGODB_PASSWORD=<password> flask --app app run --debugger --reload
curl -X GET -i -w '\n' localhost:5000/health
```

`MONGODB_USERNAME` and `MONGODB_PASSWORD` are optional: without them the service connects to
`mongodb://$MONGODB_SERVICE` (as on OpenShift, where only `MONGODB_SERVICE` is set).
