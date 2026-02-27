import unittest
from datetime import datetime, timedelta
from main import VotingSystem, VoteType, PollStatus

class TestVotingSystem(unittest.TestCase):
    def setUp(self):
        self.system = VotingSystem()
        
        # Регистрируем пользователей
        self.user1 = self.system.register_user("alice", "alice@example.com")
        self.user2 = self.system.register_user("bob", "bob@example.com")
        self.user3 = self.system.register_user("charlie", "charlie@example.com")
        
        # Создаем опрос
        self.poll = self.system.create_poll(
            "Любимый язык программирования",
            "Какой язык вы предпочитаете?",
            self.user1,
            VoteType.SINGLE,
            datetime.now() + timedelta(days=7)
        )
        
        # Добавляем варианты
        self.option1 = self.poll.add_option("Python")
        self.option2 = self.poll.add_option("JavaScript")
        self.option3 = self.poll.add_option("Java")
        
        # Запускаем опрос
        self.poll.start_poll()
    
    def test_register_user(self):
        user = self.system.register_user("david", "david@example.com")
        self.assertEqual(user.username, "david")
        self.assertEqual(user.email, "david@example.com")
        self.assertIn(user.id, self.system.users)
        self.assertEqual(user.votes_cast, 0)
        self.assertEqual(user.polls_created, 0)
        self.assertFalse(user.is_verified)
    
    def test_create_poll(self):
        poll = self.system.create_poll(
            "Новый опрос",
            "Вопрос?",
            self.user2,
            VoteType.MULTIPLE,
            datetime.now() + timedelta(days=3)
        )
        
        self.assertEqual(poll.title, "Новый опрос")
        self.assertEqual(poll.question, "Вопрос?")
        self.assertEqual(poll.created_by.id, self.user2.id)
        self.assertEqual(poll.status, PollStatus.DRAFT)
        self.assertEqual(poll.vote_type, VoteType.MULTIPLE)
        self.assertIn(poll.id, self.system.polls)
        self.assertEqual(self.user2.polls_created, 1)
        
        # Проверка создания опроса незарегистрированным пользователем
        fake_user = type('obj', (object,), {'id': 'fake'})
        with self.assertRaises(ValueError):
            self.system.create_poll("Test", "Question", fake_user)
    
    def test_add_and_remove_option(self):
        # Добавление варианта
        option = self.poll.add_option("C++")
        self.assertEqual(len(self.poll.options), 4)
        self.assertIn(option, self.poll.options)
        
        # Удаление варианта без голосов
        removed = self.poll.remove_option(option.id)
        self.assertTrue(removed)
        self.assertEqual(len(self.poll.options), 3)
        
        # Попытка удалить вариант с голосами
        self.system.vote(self.poll.id, self.user2.id, [self.option1.id])
        removed = self.poll.remove_option(self.option1.id)
        self.assertFalse(removed)
        self.assertEqual(len(self.poll.options), 3)
    
    def test_single_vote(self):
        # Первый голос
        result = self.system.vote(self.poll.id, self.user2.id, [self.option1.id])
        self.assertTrue(result["success"])
        self.assertEqual(result["options"], ["Python"])
        
        # Проверка обновления счетчиков
        self.assertEqual(self.option1.votes, 1)
        self.assertIn(self.user2.id, self.option1.voters)
        self.assertEqual(self.poll.total_votes, 1)
        self.assertEqual(self.user2.votes_cast, 1)
        
        # Повторный голос от того же пользователя
        result = self.system.vote(self.poll.id, self.user2.id, [self.option2.id])
        self.assertFalse(result["success"])
        self.assertEqual(result["error"], "User has already voted")
        
        # Голос с несколькими вариантами (недопустимо для SINGLE)
        result = self.system.vote(self.poll.id, self.user3.id, [self.option1.id, self.option2.id])
        self.assertFalse(result["success"])
        self.assertEqual(result["error"], "Single vote requires exactly one option")
    
    def test_multiple_vote(self):
        # Создаем опрос с множественным выбором
        multiple_poll = self.system.create_poll(
            "Выберите языки",
            "Какие языки вы знаете?",
            self.user1,
            VoteType.MULTIPLE
        )
        opt1 = multiple_poll.add_option("Python")
        opt2 = multiple_poll.add_option("JavaScript")
        opt3 = multiple_poll.add_option("Java")
        multiple_poll.start_poll()
        
        # Голосование за несколько вариантов
        result = self.system.vote(multiple_poll.id, self.user2.id, [opt1.id, opt2.id])
        self.assertTrue(result["success"])
        self.assertEqual(len(result["options"]), 2)
        self.assertIn("Python", result["options"])
        self.assertIn("JavaScript", result["options"])
        
        self.assertEqual(opt1.votes, 1)
        self.assertEqual(opt2.votes, 1)
        self.assertEqual(opt3.votes, 0)
        self.assertEqual(multiple_poll.total_votes, 1)
    
    def test_vote_in_inactive_poll(self):
        # Голосование в черновике
        draft_poll = self.system.create_poll(
            "Черновик",
            "Вопрос",
            self.user1
        )
        draft_poll.add_option("Option 1")
        
        result = self.system.vote(draft_poll.id, self.user2.id, [draft_poll.options[0].id])
        self.assertFalse(result["success"])
        self.assertEqual(result["error"], "Poll is not active")
        
        # Голосование в закрытом опросе
        self.poll.close_poll()
        result = self.system.vote(self.poll.id, self.user3.id, [self.option1.id])
        self.assertFalse(result["success"])
    
    def test_vote_after_expiration(self):
        # Создаем опрос с истекшим сроком
        expired_poll = self.system.create_poll(
            "Просроченный",
            "Вопрос",
            self.user1,
            end_time=datetime.now() - timedelta(days=1)
        )
        expired_poll.add_option("Option 1")
        expired_poll.start_poll()
        
        result = self.system.vote(expired_poll.id, self.user2.id, [expired_poll.options[0].id])
        self.assertFalse(result["success"])
        self.assertEqual(result["error"], "Poll has ended")
    
    def test_get_results(self):
        # Голосование
        self.system.vote(self.poll.id, self.user2.id, [self.option1.id])
        self.system.vote(self.poll.id, self.user3.id, [self.option2.id])
        
        results = self.system.get_results(self.poll.id)
        
        self.assertEqual(results["poll_id"], self.poll.id)
        self.assertEqual(results["total_votes"], 2)
        self.assertEqual(len(results["options"]), 3)
        
        # Проверка сортировки (Python и JavaScript должны быть первыми)
        self.assertEqual(results["options"][0]["text"], "Python")
        self.assertEqual(results["options"][0]["votes"], 1)
        self.assertEqual(results["options"][1]["text"], "JavaScript")
        self.assertEqual(results["options"][1]["votes"], 1)
        
        # Проверка процентов
        self.assertEqual(results["options"][0]["percentage"], 50.0)
        self.assertEqual(results["options"][1]["percentage"], 50.0)
        self.assertEqual(results["options"][2]["percentage"], 0.0)
    
    def test_get_user_votes(self):
        # Голосование в разных опросах
        self.system.vote(self.poll.id, self.user2.id, [self.option1.id])
        
        poll2 = self.system.create_poll(
            "Опрос 2",
            "Вопрос 2",
            self.user1
        )
        opt2 = poll2.add_option("Да")
        poll2.start_poll()
        self.system.vote(poll2.id, self.user2.id, [opt2.id])
        
        user_votes = self.system.get_user_votes(self.user2.id)
        
        self.assertEqual(user_votes["user_id"], self.user2.id)
        self.assertEqual(user_votes["username"], "bob")
        self.assertEqual(user_votes["total_votes_cast"], 2)
        self.assertEqual(len(user_votes["votes"]), 2)
    
    def test_get_active_and_expired_polls(self):
        # Создаем разные опросы
        active = self.system.create_poll(
            "Активный",
            "Вопрос",
            self.user1,
            end_time=datetime.now() + timedelta(days=1)
        )
        active.start_poll()
        
        expired = self.system.create_poll(
            "Истекший",
            "Вопрос",
            self.user1,
            end_time=datetime.now() - timedelta(days=1)
        )
        expired.start_poll()
        
        # Проверка активных
        active_polls = self.system.get_active_polls()
        self.assertIn(active, active_polls)
        self.assertNotIn(expired, active_polls)
        
        # Проверка истекших
        expired_polls = self.system.get_expired_polls()
        self.assertEqual(len(expired_polls), 1)
        self.assertEqual(expired_polls[0].id, expired.id)
        self.assertEqual(expired.status, PollStatus.CLOSED)
        self.assertNotIn(expired.id, self.system.polls)
        self.assertIn(expired.id, self.system.closed_polls)
    
    def test_search_polls(self):
        results = self.system.search_polls("программирования")
        self.assertEqual(len(results), 1)
        self.assertEqual(results[0].id, self.poll.id)
        
        results = self.system.search_polls("язык")
        self.assertEqual(len(results), 1)
        
        results = self.system.search_polls("несуществующий")
        self.assertEqual(len(results), 0)
    
    def test_get_statistics(self):
        # Голосование
        self.system.vote(self.poll.id, self.user2.id, [self.option1.id])
        self.system.vote(self.poll.id, self.user3.id, [self.option2.id])
        
        stats = self.system.get_statistics()
        
        self.assertEqual(stats["total_users"], 3)
        self.assertEqual(stats["total_polls"], 1)
        self.assertEqual(stats["active_polls"], 1)
        self.assertEqual(stats["total_votes_cast"], 2)
        self.assertEqual(stats["avg_votes_per_poll"], 2.0)
        
        # Проверка топ-избирателей
        self.assertEqual(len(stats["top_voters"]), 3)
        self.assertEqual(stats["top_voters"][0][0], "bob")  # bob с 1 голосом
        self.assertEqual(stats["top_voters"][1][0], "charlie")  # charlie с 1 голосом

if __name__ == '__main__':
    unittest.main()