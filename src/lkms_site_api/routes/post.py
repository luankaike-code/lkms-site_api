from flask import Blueprint, jsonify
from db import TablePostManager, Env

db = TablePostManager(Env.HOST, Env.PORT, Env.DATABASE, Env.USER, Env.PASSWORD)

post_blueprint = Blueprint("post", __name__, url_prefix="/post")

@post_blueprint.route("/count", methods=["GET"])
def get_post_using_chunk():
	try:
		post_count = db.posts_count()
		return jsonify({
			"data": {
				"post_count": post_count
			}
			}), 201
	except Exception as e:
		return jsonify({"error": f". {e}"}), 500

