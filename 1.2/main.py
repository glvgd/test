from datetime import datetime
from typing import List, Dict, Optional

class User:
    def __init__(self, username: str, email: str):
        self.id = id(self)
        self.username = username
        self.email = email
        self.created_at = datetime.now()
        self.posts_count = 0

class Post:
    def __init__(self, title: str, content: str, author: User):
        self.id = id(self)
        self.title = title
        self.content = content
        self.author = author
        self.created_at = datetime.now()
        self.updated_at = datetime.now()
        self.comments: List[Comment] = []
        self.likes = 0
        self.tags = []
    
    def add_comment(self, comment: 'Comment'):
        self.comments.append(comment)
    
    def add_like(self):
        self.likes += 1
    
    def update_content(self, new_content: str):
        self.content = new_content
        self.updated_at = datetime.now()

class Comment:
    def __init__(self, content: str, author: User, post: Post):
        self.id = id(self)
        self.content = content
        self.author = author
        self.post = post
        self.created_at = datetime.now()
        self.likes = 0

class BlogPlatform:
    def __init__(self):
        self.users: Dict[int, User] = {}
        self.posts: Dict[int, Post] = {}
        self.comments: Dict[int, Comment] = {}
        self._user_counter = 0
        self._post_counter = 0
        self._comment_counter = 0
    
    def register_user(self, username: str, email: str) -> User:
        user = User(username, email)
        user.id = self._user_counter
        self.users[self._user_counter] = user
        self._user_counter += 1
        return user
    
    def create_post(self, title: str, content: str, author_id: int) -> Optional[Post]:
        author = self.users.get(author_id)
        if not author:
            return None
        
        post = Post(title, content, author)
        post.id = self._post_counter
        self.posts[self._post_counter] = post
        author.posts_count += 1
        self._post_counter += 1
        return post
    
    def get_post(self, post_id: int) -> Optional[Post]:
        return self.posts.get(post_id)
    
    def update_post(self, post_id: int, new_content: str) -> bool:
        post = self.get_post(post_id)
        if not post:
            return False
        post.update_content(new_content)
        return True
    
    def delete_post(self, post_id: int) -> bool:
        if post_id in self.posts:
            post = self.posts[post_id]
            post.author.posts_count -= 1
            del self.posts[post_id]
            return True
        return False
    
    def add_comment(self, post_id: int, author_id: int, content: str) -> Optional[Comment]:
        post = self.get_post(post_id)
        author = self.users.get(author_id)
        
        if not post or not author:
            return None
        
        comment = Comment(content, author, post)
        comment.id = self._comment_counter
        self.comments[self._comment_counter] = comment
        post.add_comment(comment)
        self._comment_counter += 1
        return comment
    
    def delete_comment(self, comment_id: int) -> bool:
        if comment_id in self.comments:
            comment = self.comments[comment_id]
            comment.post.comments.remove(comment)
            del self.comments[comment_id]
            return True
        return False
    
    def get_user_posts(self, user_id: int) -> List[Post]:
        user = self.users.get(user_id)
        if not user:
            return []
        return [post for post in self.posts.values() if post.author.id == user_id]
    
    def search_posts_by_tag(self, tag: str) -> List[Post]:
        return [post for post in self.posts.values() if tag in post.tags]
    
    def get_recent_posts(self, limit: int = 10) -> List[Post]:
        sorted_posts = sorted(
            self.posts.values(),
            key=lambda p: p.created_at,
            reverse=True
        )
        return sorted_posts[:limit]