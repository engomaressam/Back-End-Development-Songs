from . import app
import os
import json
import pymongo
from flask import jsonify, request, make_response, abort, url_for  # noqa; F401
from pymongo import MongoClient
from bson import json_util
from pymongo.errors import OperationFailure
from pymongo.results import InsertOneResult
from bson.objectid import ObjectId
import sys

SITE_ROOT = os.path.realpath(os.path.dirname(__file__))
json_url = os.path.join(SITE_ROOT, "data", "songs.json")
songs_list: list = json.load(open(json_url))

# client = MongoClient(
#     f"mongodb://{app.config['MONGO_USERNAME']}:{app.config['MONGO_PASSWORD']}@localhost")
mongodb_service = os.environ.get('MONGODB_SERVICE')
mongodb_username = os.environ.get('MONGODB_USERNAME')
mongodb_password = os.environ.get('MONGODB_PASSWORD')
mongodb_port = os.environ.get('MONGODB_PORT')

print(f'The value of MONGODB_SERVICE is: {mongodb_service}')

if mongodb_service == None:
    app.logger.error('Missing MongoDB server in the MONGODB_SERVICE variable')
    # abort(500, 'Missing MongoDB server in the MONGODB_SERVICE variable')
    sys.exit(1)

if mongodb_username and mongodb_password:
    url = f"mongodb://{mongodb_username}:{mongodb_password}@{mongodb_service}"
else:
    url = f"mongodb://{mongodb_service}"


# Log the server only: the URL may hold the password.
print(f"connecting to MongoDB at {mongodb_service}")

try:
    client = MongoClient(url)
except OperationFailure as e:
    app.logger.error(f"Authentication error: {str(e)}")

db = client.songs
db.songs.drop()
db.songs.insert_many(songs_list)

def parse_json(data):
    return json.loads(json_util.dumps(data))

######################################################################
# INSERT CODE HERE
######################################################################


######################################################################
# RETURN HEALTH OF THE APP
######################################################################
@app.route("/health")
def healthz():
    return jsonify(dict(status="OK")), 200


######################################################################
# COUNT THE NUMBER OF SONGS
######################################################################
@app.route("/count")
def count():
    """return the number of documents in the songs collection"""
    count = db.songs.count_documents({})
    return {"count": count}, 200


######################################################################
# GET ALL SONGS
######################################################################
@app.route("/song", methods=["GET"])
def songs():
    """return all songs as {"songs": [...]}"""
    results = list(db.songs.find({}))
    return {"songs": parse_json(results)}, 200


######################################################################
# GET A SONG
######################################################################
@app.route("/song/<int:id>", methods=["GET"])
def get_song_by_id(id):
    """return one song by its id, or 404"""
    song = db.songs.find_one({"id": id})
    if not song:
        return {"message": f"song with id {id} not found"}, 404
    return parse_json(song), 200


######################################################################
# CREATE A SONG
######################################################################
@app.route("/song", methods=["POST"])
def create_song():
    """insert a song; 302 if a song with the same id already exists"""
    song_in = request.get_json()
    if not song_in or "id" not in song_in:
        return {"message": "invalid song: an id is required"}, 400

    song = db.songs.find_one({"id": song_in["id"]})
    if song:
        return {"Message": f"song with id {song_in['id']} already present"}, 302

    insert_id: InsertOneResult = db.songs.insert_one(song_in)
    return {"inserted id": parse_json(insert_id.inserted_id)}, 201


######################################################################
# UPDATE A SONG
######################################################################
@app.route("/song/<int:id>", methods=["PUT"])
def update_song(id):
    """update the song with the given id: 201 with the song, 200 if nothing changed, or 404"""
    song_in = request.get_json()

    song = db.songs.find_one({"id": id})
    if song is None:
        return {"message": "song not found"}, 404

    result = db.songs.update_one({"id": id}, {"$set": song_in})
    if result.modified_count == 0:
        return {"message": "song found, but nothing updated"}, 200
    return parse_json(db.songs.find_one({"id": id})), 201


######################################################################
# DELETE A SONG
######################################################################
@app.route("/song/<int:id>", methods=["DELETE"])
def delete_song(id):
    """delete the song with the given id: 204, or 404"""
    result = db.songs.delete_one({"id": id})
    if result.deleted_count == 0:
        return {"message": "song not found"}, 404
    return "", 204
