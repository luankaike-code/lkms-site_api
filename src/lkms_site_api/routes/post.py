from flask import Blueprint, request, jsonify
from db import TablePostManager, Env as EnvDatabase
from .env import Env as EnvRoute
import math

db = TablePostManager(EnvDatabase.HOST, EnvDatabase.PORT, EnvDatabase.DATABASE, EnvDatabase.USER, EnvDatabase.PASSWORD)
COUNT_FOR_CHUNK = 20

post_blueprint = Blueprint("post", __name__, url_prefix="/post")

@post_blueprint.route("/count", methods=["GET"])
def get_post_count():
	try:
		post_count = db.get_posts_count()
		return jsonify({
			"data": {
				"post_count": post_count
			}
			}), 201
	except Exception as e:
		return jsonify({"error": f"{e}"}), 500

@post_blueprint.route("/<int:id>", methods=["GET"])
def get_post(id: int):	
	try:
		post_data = db.get_post(id)

		if not post_data:
			return jsonify({"error": f"Invalid post id"}), 400

		return jsonify({
			"data": {
				"post_data": post_data[0]
			}
			}), 201
	except Exception as e:
		return jsonify({"error": f"{e}"}), 500


@post_blueprint.route("/chunk/<int:chunk>", methods=["GET"])
def get_post_using_chunk(chunk: int):	
	try:
		post_count = db.get_posts_count()
		last_chunk = max(math.ceil(post_count/COUNT_FOR_CHUNK), 1)

		if chunk <= 0:
			return jsonify({"error": "Invalid chunk interval. Chunk is 0 or below"}), 400
		elif last_chunk < chunk and last_chunk > 0:
			return jsonify({"error": f"Invalid chunk interval. Chunk is greater than last chunk({last_chunk})"}), 400

		posts = db.get_posts_using_chunk(chunk, COUNT_FOR_CHUNK)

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

@post_blueprint.route("/create/tag/", methods=["POST"])
def create_new_tag():
	try:
		data = request.get_json()

		if not EnvRoute.KEY == data.get("key"):
			return jsonify({"error": "Invalid key"}), 401

		tag_name = data.get("tag_name")
		if not tag_name:
			return jsonify({"error": "Define tag_name field on resquest body"}), 400

		db.create_new_tag(tag_name)

		return jsonify({"message": "Tag created"}), 201
	except Exception as e:
		return jsonify({"error": f"{e}"}), 500

@post_blueprint.route("/create/", methods=["POST"])
def create_new_post():
	try:
		if not EnvRoute.KEY == request.form.get("key"):
			return jsonify({"error": "Invalid key"}), 401

		title = request.form.get("title")
		if not title:
			return jsonify({"error": "Define title field on resquest body"}), 400

		description = request.form.get("description")
		if not description:
			return jsonify({"error": "Define description field on resquest body"}), 400

		tags = request.form.getlist("tags")
		if not tags:
			return jsonify({"error": "Define tags field on resquest body"}), 400

		tags_are_avaiable, invalid_tag = db.tags_are_avaiable(tags)
		if not tags_are_avaiable:
			return jsonify({"error": f"Tag {invalid_tag} is not avaiable"}), 400

		md_file = request.files.get("markdown")
		if not md_file:
					return jsonify({"error": "Send markdown file on body"}), 400

		asset_files = request.files.getlist("assets")

		db.create_new_post(title, description, tags, md_file, asset_files)

		return jsonify({"message": "Post created"}), 201
	except Exception as e:
		return jsonify({"error": f"{e}"}), 500