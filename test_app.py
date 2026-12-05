import os
import sqlite3
import tempfile
import unittest

_tmp = tempfile.TemporaryDirectory()
os.environ["BOOKMARKS_DB"] = os.path.join(_tmp.name, "test.db")

from app import app, init_db  # noqa: E402


class BookmarkApiTests(unittest.TestCase):
    def setUp(self):
        app.testing = True
        self.client = app.test_client()
        init_db()
        with sqlite3.connect(os.environ["BOOKMARKS_DB"]) as connection:
            connection.execute("DELETE FROM bookmarks")

    def create(self, **overrides):
        payload = {"title": "Flask docs", "url": "flask.palletsprojects.com", "tags": "python, flask"}
        payload.update(overrides)
        return self.client.post("/api/bookmarks", json=payload)

    def test_create_adds_scheme_and_tags(self):
        response = self.create()
        self.assertEqual(response.status_code, 201)
        body = response.get_json()
        self.assertEqual(body["url"], "https://flask.palletsprojects.com")
        self.assertEqual(body["tags"], ["python", "flask"])

    def test_search_by_title_and_tag(self):
        self.create()
        self.create(title="React docs", url="react.dev", tags="javascript")

        by_title = self.client.get("/api/bookmarks?q=react").get_json()
        by_tag = self.client.get("/api/bookmarks?tag=python").get_json()

        self.assertEqual(len(by_title), 1)
        self.assertEqual(by_title[0]["title"], "React docs")
        self.assertEqual(len(by_tag), 1)
        self.assertEqual(by_tag[0]["title"], "Flask docs")

    def test_toggle_favorite(self):
        created = self.create().get_json()
        response = self.client.patch(f"/api/bookmarks/{created['id']}", json={"favorite": True})
        self.assertTrue(response.get_json()["favorite"])

    def test_delete(self):
        created = self.create().get_json()
        self.assertEqual(self.client.delete(f"/api/bookmarks/{created['id']}").status_code, 204)
        self.assertEqual(self.client.get("/api/bookmarks").get_json(), [])

    def test_requires_title(self):
        self.assertEqual(self.create(title="").status_code, 400)

    def test_requires_url(self):
        self.assertEqual(self.create(url="").status_code, 400)


if __name__ == "__main__":
    unittest.main()