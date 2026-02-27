import unittest
from main import BlogPlatform

class TestBlogPlatform(unittest.TestCase):
    def setUp(self):
        self.platform = BlogPlatform()
        self.user1 = self.platform.register_user("john_doe", "john@example.com")
        self.user2 = self.platform.register_user("jane_smith", "jane@example.com")
        self.post1 = self.platform.create_post("First Post", "Content 1", self.user1.id)
        self.post2 = self.platform.create_post("Second Post", "Content 2", self.user2.id)
    
    def test_user_registration(self):
        user = self.platform.register_user("new_user", "new@example.com")
        self.assertEqual(user.username, "new_user")
        self.assertEqual(user.email, "new@example.com")
        self.assertIn(user.id, self.platform.users)
        self.assertEqual(user.posts_count, 0)
    
    def test_create_post(self):
        post = self.platform.create_post("Test Post", "Test Content", self.user1.id)
        self.assertIsNotNone(post)
        self.assertEqual(post.title, "Test Post")
        self.assertEqual(post.content, "Test Content")
        self.assertEqual(post.author.id, self.user1.id)
        self.assertIn(post.id, self.platform.posts)
        self.assertEqual(self.user1.posts_count, 2)  # Было 1, стало 2
    
    def test_update_post(self):
        updated = self.platform.update_post(self.post1.id, "Updated Content")
        self.assertTrue(updated)
        post = self.platform.get_post(self.post1.id)
        self.assertEqual(post.content, "Updated Content")
        self.assertGreater(post.updated_at, post.created_at)
    
    def test_delete_post(self):
        initial_count = len(self.platform.posts)
        user_posts_before = self.user1.posts_count
        
        deleted = self.platform.delete_post(self.post1.id)
        self.assertTrue(deleted)
        self.assertEqual(len(self.platform.posts), initial_count - 1)
        self.assertEqual(self.user1.posts_count, user_posts_before - 1)
        self.assertIsNone(self.platform.get_post(self.post1.id))
    
    def test_add_and_delete_comment(self):
        comment = self.platform.add_comment(self.post1.id, self.user2.id, "Great post!")
        self.assertIsNotNone(comment)
        self.assertEqual(comment.content, "Great post!")
        self.assertEqual(comment.author.id, self.user2.id)
        self.assertIn(comment, self.post1.comments)
        
        # Проверка удаления комментария
        initial_comments_count = len(self.post1.comments)
        deleted = self.platform.delete_comment(comment.id)
        self.assertTrue(deleted)
        self.assertEqual(len(self.post1.comments), initial_comments_count - 1)
        self.assertNotIn(comment, self.post1.comments)
    
    def test_get_user_posts(self):
        user_posts = self.platform.get_user_posts(self.user1.id)
        self.assertEqual(len(user_posts), 1)
        self.assertEqual(user_posts[0].author.id, self.user1.id)
        
        # Добавляем еще один пост
        self.platform.create_post("Another Post", "Content", self.user1.id)
        user_posts = self.platform.get_user_posts(self.user1.id)
        self.assertEqual(len(user_posts), 2)
    
    def test_recent_posts(self):
        # Создаем несколько постов с разным временем
        import time
        post3 = self.platform.create_post("Recent Post", "Content", self.user1.id)
        time.sleep(0.1)
        post4 = self.platform.create_post("Newest Post", "Content", self.user2.id)
        
        recent = self.platform.get_recent_posts(2)
        self.assertEqual(len(recent), 2)
        self.assertEqual(recent[0].id, post4.id)  # Самый новый первый
        self.assertEqual(recent[1].id, post3.id)

if __name__ == '__main__':
    unittest.main()