from flask import Blueprint, request, jsonify
from db import TablePostManager, Env
import math

db = TablePostManager(Env.HOST, Env.PORT, Env.DATABASE, Env.USER, Env.PASSWORD)
COUNT_FOR_CHUNK = 20

post_blueprint = Blueprint("post", __name__, url_prefix="/post")

@post_blueprint.route("/count", methods=["GET"])
def get_post_count():
	try:
		post_count = db.posts_count()
		return jsonify({
			"data": {
				"post_count": post_count
			}
			}), 201
	except Exception as e:
		return jsonify({"error": f". {e}"}), 500

@post_blueprint.route("/chunk/<int:chunk>", methods=["GET"])
def get_post_using_chunk(chunk: int):	
	try:
		post_count = db.posts_count()
		last_chunk = max(math.ceil(post_count/COUNT_FOR_CHUNK), 1)

		if chunk <= 0:
			return jsonify({"error": "Invalid chunk interval. Chunk is 0 or below"}), 400
		elif last_chunk < chunk and last_chunk > 0:
			return jsonify({"error": f"Invalid chunk interval. Chunk is greater than last chunk({last_chunk})"}), 400

		posts = db.posts_chunk(chunk, COUNT_FOR_CHUNK)

		return jsonify({
			"data": {
				"posts": posts,
				"last_chunk": last_chunk
			}
			}), 201
	except Exception as e:
		return jsonify({"error": f"{e}"}), 500

@post_blueprint.route("/all_tags/", methods=["GET"])
def get_all_tags():	
	try:
		data = db.get_all_tags()

		return jsonify({"data": data}), 201
	except Exception as e:
		return jsonify({"error": f"{e}"}), 500