import unittest
from app import create_app, db
from app.posts.models import Post


class PostTestCase(unittest.TestCase):
    def setUp(self):
        self.app = create_app("testing")
        self.client = self.app.test_client()
        with self.app.app_context():
            db.create_all()

    def tearDown(self):
        with self.app.app_context():
            db.session.remove()
            db.drop_all()

    def test_create_post(self):
        with self.app.app_context():
            response = self.client.post(
                "/post/create",
                data={
                    "title": "My first post",
                    "content": "This is TDD!",
                    "is_active": "y",
                    "publish_date": "2026-11-29T12:00",
                    "category": "tech",
                },
                follow_redirects=True,
            )
            self.assertEqual(response.status_code, 200)
            self.assertIn(b"Post added successfully", response.data)
            post = db.session.scalar(db.select(Post).where(Post.title == "My first post"))
            self.assertIsNotNone(post)
            self.assertEqual(post.content, "This is TDD!")

    def test_list_posts(self):
        with self.app.app_context():
            db.session.add(Post(title="Post 1", content="Content 1"))
            db.session.commit()
            response = self.client.get("/post/")
            self.assertEqual(response.status_code, 200)
            self.assertIn(b"Post 1", response.data)

    def test_view_post_detail(self):
        with self.app.app_context():
            post = Post(title="Detail Post", content="Full text")
            db.session.add(post)
            db.session.commit()
            response = self.client.get(f"/post/{post.id}")
            self.assertEqual(response.status_code, 200)
            self.assertIn(b"Detail Post", response.data)

    def test_update_post(self):
        with self.app.app_context():
            post = Post(title="Old Title", content="Old Content")
            db.session.add(post)
            db.session.commit()
            response = self.client.post(
                f"/post/{post.id}/update",
                data={
                    "title": "New Title",
                    "content": "New Content",
                    "is_active": "y",
                    "publish_date": "2026-11-29T12:00",
                    "category": "news",
                },
                follow_redirects=True,
            )
            self.assertEqual(response.status_code, 200)
            updated = db.session.get(Post, post.id)
            self.assertEqual(updated.title, "New Title")

    def test_delete_post(self):
        with self.app.app_context():
            post = Post(title="To Delete", content="Bye")
            db.session.add(post)
            db.session.commit()
            post_id = post.id
            response = self.client.post(f"/post/{post_id}/delete", follow_redirects=True)
            self.assertEqual(response.status_code, 200)
            self.assertIsNone(db.session.get(Post, post_id))

    def test_404_not_found(self):
        response = self.client.get("/post/9999")
        self.assertEqual(response.status_code, 404)