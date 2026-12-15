from flask import Blueprint, jsonify

post_blueprint = Blueprint("post", __name__, url_prefix="/post")

@post_blueprint.route("/<int:chunk>", methods=["GET"])
def get_post_using_chunk(chunk):
	try:
		return jsonify({"message": f"posts on chunk[{chunk}]"}), 201
	except Exception as e:
		return jsonify({"error": f"error to get post on chunk[{chunk}]. {e}"}), 500