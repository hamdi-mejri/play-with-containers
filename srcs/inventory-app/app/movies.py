from flask import (
    Blueprint, request, make_response, jsonify
)
from app.extensions import db

from sqlalchemy.orm.exc import NoResultFound


class Movie(db.Model):
    __tablename__ = "movies"

    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String())
    description = db.Column(db.String())

    def __init__(self, title, description):
        self.title = title
        self.description = description


bp = Blueprint("movies", __name__)


@bp.route("/api/movies", methods=["GET"])
def get_movies():
    print("[GET] /api/movies called")
    movies = Movie.query.all()
    result = [{
        "id": movie.id,
        "title": movie.title,
        "description": movie.description
    } for movie in movies]

    filter_name = request.args.get("title", None)
    if filter_name is not None:
        result = [movie for movie in result if filter_name in movie['title']]
        print(f"Filtering movies by title containing: {filter_name}")

    print(f"Returning {len(result)} movies")
    return jsonify(movies=result), 200


@bp.route("/api/movies", methods=["POST"])
def post_movies():
    print("[POST] /api/movies called")
    if not request.is_json:
        print("Request body is not JSON")
        return make_response(
            jsonify({"error": "body must be json"}), 400
        )

    data = request.get_json()
    print("Data received:", data)
    try:
        new_movie = Movie(
            title=data["title"], description=data["description"]
        )
        db.session.add(new_movie)
        db.session.commit()
        print(f"Movie '{new_movie.title}' inserted successfully with id {new_movie.id}")
        return {
            "message": f"movie {new_movie.title} inserted successfully"
        }
    except Exception as inst:
        print("Error during movie insertion:", inst)
        return make_response(
            jsonify({"error": f"{inst} is required"}), 400
        )


@bp.route("/api/movies", methods=["DELETE"])
def delete_movies():
    try:
        db.session.query(Movie).delete()
        db.session.commit()
        print("[DELETE] All movies deleted successfully")
        return {"message": "all movies deleted successfully"}
    except Exception as inst:
        print("Error during deleting movies:", inst)
        return make_response(
            jsonify({"error": f"{inst} occured"}),
            500
        )


@bp.route("/api/movies/<int:id>", methods=["GET"])
def get_movies_id(id):
    try:
        print(f"[GET] /api/movies/{id} called")
        movie = Movie.query.where(Movie.id == id).one()
        return {
            "id": movie.id,
            "title": movie.title,
            "description": movie.description
        }
    except Exception as inst:
        print(f"Error fetching movie id={id}:", inst)
        return make_response(
            jsonify({"error": f"{inst}"}),
            404
        )


@bp.route("/api/movies/<int:id>", methods=["PUT"])
def put_movies_id(id):
    print(f"[PUT] /api/movies/{id} called")
    if not request.is_json:
        print("Request body is not JSON")
        return make_response(
            jsonify({"error": "body must be json"}), 400
        )

    data = request.get_json()
    print("Data received for update:", data)
    try:
        movie = Movie.query.filter_by(id=id).one()
        if "title" in data.keys():
            movie.title = data["title"]
        if "description" in data.keys():
            movie.description = data["description"]
        db.session.commit()
        print(f"Movie id={movie.id} updated")
        return {
            "message": f"movie {movie.id} updated"
        }
    except NoResultFound:
        print(f"Movie id={id} not found")
        return make_response(
            jsonify(error=f"{id} is not present"), 404
        )


@bp.route("/api/movies/<int:id>", methods=["DELETE"])
def delete_movies_id(id):
    try:
        print(f"[DELETE] /api/movies/{id} called")
        movie = Movie.query.where(Movie.id == id).one()
        db.session.delete(movie)
        db.session.commit()
        print(f"Movie '{movie.title}' deleted")
        return {"message": f"{movie.title} deleted"}
    except Exception as inst:
        print(f"Error deleting movie id={id}:", inst)
        return make_response(
            jsonify({"error": f"{inst}"}),
            500
        )
