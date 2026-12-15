from flask import Flask
from .routes import post_blueprint

app = Flask(__name__)

class Api:
	@staticmethod
	def __all_regsiter_routes():
		app.register_blueprint(post_blueprint)

	@staticmethod
	def run():
		Api.__all_regsiter_routes()
		
		app.run(
			debug=True,
			port=5356
		)