from .database_commands_manager import DatabaseCommandsManager
from datetime import datetime
from werkzeug.datastructures import FileStorage
from werkzeug.utils import secure_filename
from mysql.connector.types import RowItemType, RowType
from typing import List, Dict, Any
import os

class TablePostManager(DatabaseCommandsManager):
	def __init__(self, host: str, port: int, database: str, user: str, password: str):
		super().__init__(host, port , database, user, password)

		self.table_post_name = "posts"
		self.table_tag_name = "tags"
		self.table_tagXpost_name = "tagsXposts"

		self.__ensure_that_tables_exist()

	def __ensure_that_tables_exist(self) -> None:
		self._create_if_not_exist_table_encapsulated(self.table_post_name, [
			"id INT UNSIGNED AUTO_INCREMENT PRIMARY KEY",
			"title VARCHAR(255) NOT NULL UNIQUE",
			"content_path VARCHAR(255) NOT NULL",
			"description VARCHAR(255) NOT NULL",
			"date TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP"
		])

		self._create_if_not_exist_table_encapsulated(self.table_tag_name, [
			"id INT UNSIGNED AUTO_INCREMENT PRIMARY KEY",
			"name varchar(50) NOT NULL UNIQUE",
		])

		self._create_if_not_exist_table_encapsulated(self.table_tagXpost_name, [
			"post_id INT UNSIGNED NOT NULL",
			"tag_id INT UNSIGNED NOT NULL",
			"PRIMARY KEY (post_id, tag_id)",
			f"CONSTRAINT fk_post_tags_post FOREIGN KEY (post_id) REFERENCES {self.table_post_name}(id) ON DELETE CASCADE",
			f"CONSTRAINT fk_post_tags_tag FOREIGN KEY (tag_id) REFERENCES {self.table_tag_name}(id) ON DELETE RESTRICT"
		])

	def get_posts_count(self) -> int:
		data = self._execute_select_count(self.table_post_name, "*")

		return list(data[0].values())[0]

	def get_post(self, id: int) -> (List[RowType | Dict[str, RowItemType]] | Any):
		return self._execute_select(self.table_post_name, ["*"], "id = %s", values=[id])

	def get_posts_using_chunk(self, chunk: int, count_for_chunk: int) -> int:
			data = self._execute_custom_query(f"""
				SELECT
						p.id,
						p.title,
						p.content_path,
						p.description,
						p.date,
						COALESCE(GROUP_CONCAT(t.name ORDER BY t.name SEPARATOR ','), '') AS tags
				FROM {self.table_post_name} p
				LEFT JOIN {self.table_tagXpost_name} txp ON txp.post_id = p.id
				LEFT JOIN {self.table_tag_name} t ON t.id = txp.tag_id
				GROUP BY p.id, p.title, p.content_path, p.description, p.date
				ORDER BY p.date DESC, p.id DESC
				LIMIT %s OFFSET %s
				""",
				values=[
					count_for_chunk, 
					(chunk-1)*count_for_chunk
				]
			)


			formated_data = []

			for x in data:

				x["tags"]= x["tags"].split(",")
				formated_data.append(x)
	
			return formated_data

	def get_all_tags(self):
		data = self._execute_select(self.table_tag_name, ["name"], extra_query="ORDER BY name ASC")

		formated_data = [x["name"] for x in data]

		return formated_data

	def tags_are_avaiable(self, tags: list[str]) -> tuple[bool, str]:
		avaiable_tags = self.get_all_tags()

		for tag in tags:
					if not tag in avaiable_tags:
						return False, tag
					
		return True, ""

	def get_tag_id_using_name(self, tag: str) -> int:
		return self._execute_select(self.table_tag_name, ["id"], "name = %s", values=[tag])[0]["id"]

	def create_relation_tag_post(self, tag_id: int, post_id: int) -> None:
		self._execute_insert_encapsulated(self.table_tagXpost_name, ["post_id", "tag_id"], values=[post_id, tag_id])

	def create_new_tag(self, tag_name: str) -> None:
		self._execute_insert_encapsulated(self.table_tag_name, ["name"], [tag_name])

	def create_new_post(self, title: str, description: str, tags: list[str], md_file: FileStorage, asset_files: list[FileStorage] = []) -> None:
		tags_are_avaiable, tag_invalid = self.tags_are_avaiable(tags)
		if not tags_are_avaiable:
			raise Exception(f"Tag {tag_invalid} is invalid")

		md_store_directory = ".post_content"
		assets_store_directory = ".post_assets"

		os.makedirs(md_store_directory, exist_ok=True)
		os.makedirs(assets_store_directory, exist_ok=True)

		date_now = datetime.today().strftime('%Y-%m-%d_%H-%M-%S')
		prefix_filename = f"{secure_filename(title)}-{date_now}"

		md_filename = f"{prefix_filename}-{secure_filename(md_file.filename)}"
		md_dest = f"{md_store_directory}/{md_filename}"
		md_file.save(md_dest)		

		for asset_file in asset_files:
			if not asset_file or not asset_file.filename:
				continue

			asset_filename = f"{prefix_filename}-{secure_filename(asset_file.filename)}"
			asset_dest = f"{assets_store_directory}/{asset_filename}"
			asset_file.save(asset_dest)

		post_id = self._execute_insert_encapsulated(self.table_post_name, ["title", "content_path", "description"], [title, md_dest, description])

		for tag in tags:
			tag_id = self.get_tag_id_using_name(tag)
			self.create_relation_tag_post(tag_id, post_id)