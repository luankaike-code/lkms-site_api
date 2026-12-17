from dotenv import load_dotenv
import os

load_dotenv()

class Env:
	KEY = os.getenv("KEY")