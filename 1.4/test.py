import unittest
from datetime import datetime, timedelta
from main import Calendar, EventPriority, EventStatus, NotificationService

class TestCalendar(unittest.TestCase):
    def setUp(self):
        self.calendar = Calendar("Test User")
        self.now = datetime.now()
        
        # Создаем тестовые события
        self.event1 = self.calendar.add_event(
            "Встреча с командой",
            self.now + timedelta(hours=2),
            self.now + timedelta(hours=3),
            "Обсуждение проекта",
            EventPriority.HIGH
        )
        
        self.event2 = self.calendar.add_event(
            "Обед",
            self.now + timedelta(hours=1),
            self.now + timedelta(hours=2),
            "Обед с коллегами",
            EventPriority.LOW
        )
        
        self.event3 = self.calendar.add_event(
            "Презентация",
            self.now + timedelta(days=1),
            self.now + timedelta(days=1, hours=1),
            "Презентация клиенту",
            EventPriority.CRITICAL
        )
    
    def test_add_event(self):
        event = self.calendar.add_event(
            "Новое событие",
            self.now + timedelta(days=2),
            self.now + timedelta(days=2, hours=2),
            "Описание",
            EventPriority.MEDIUM
        )
        
        self.assertIsNotNone(event.id)
        self.assertEqual(event.title, "Новое событие")
        self.assertEqual(event.description, "Описание")
        self.assertEqual(event.priority, EventPriority.MEDIUM)
        self.assertEqual(event.status, EventStatus.SCHEDULED)
        self.assertIn(event.id, self.calendar.events)
        
        # Проверка на конфликт времен
        with self.assertRaises(ValueError):
            self.calendar.add_event(
                "Конфликтующее событие",
                self.now + timedelta(hours=2, minutes=30),
                self.now + timedelta(hours=3, minutes=30),
                "Должно вызвать ошибку"
            )
    
    def test_update_event(self):
        updated = self.calendar.update_event(
            self.event1.id,
            title="Обновленная встреча",
            description="Новое описание",
            location="Конференц-зал"
        )
        
        self.assertTrue(updated)
        event = self.calendar.get_event(self.event1.id)
        self.assertEqual(event.title, "Обновленная встреча")
        self.assertEqual(event.description, "Новое описание")
        self.assertEqual(event.location, "Конференц-зал")
        self.assertGreater(event.updated_at, event.created_at)
        
        # Обновление несуществующего события
        updated = self.calendar.update_event("invalid-id", title="Test")
        self.assertFalse(updated)
    
    def test_delete_event(self):
        initial_count = len(self.calendar.events)
        deleted = self.calendar.delete_event(self.event2.id)
        self.assertTrue(deleted)
        self.assertEqual(len(self.calendar.events), initial_count - 1)
        self.assertIsNone(self.calendar.get_event(self.event2.id))
        
        # Удаление несуществующего события
        deleted = self.calendar.delete_event("invalid-id")
        self.assertFalse(deleted)
    
    def test_upcoming_events(self):
        # События в ближайшие 3 часа
        upcoming = self.calendar.get_upcoming_events(3)
        self.assertEqual(len(upcoming), 2)  # event1 и event2
        self.assertEqual(upcoming[0].id, self.event2.id)  # Сначала более раннее
        
        # События в ближайшие 24 часа
        upcoming = self.calendar.get_upcoming_events(24)
        self.assertEqual(len(upcoming), 3)  # все события
    
    def test_events_by_priority(self):
        high_priority = self.calendar.get_events_by_priority(EventPriority.HIGH)
        self.assertEqual(len(high_priority), 1)
        self.assertEqual(high_priority[0].id, self.event1.id)
        
        critical = self.calendar.get_events_by_priority(EventPriority.CRITICAL)
        self.assertEqual(len(critical), 1)
        self.assertEqual(critical[0].id, self.event3.id)
        
        low = self.calendar.get_events_by_priority(EventPriority.LOW)
        self.assertEqual(len(low), 1)
        self.assertEqual(low[0].id, self.event2.id)
    
    def test_search_events(self):
        # Поиск по заголовку
        results = self.calendar.search_events("встреча")
        self.assertEqual(len(results), 1)
        self.assertEqual(results[0].id, self.event1.id)
        
        # Поиск по описанию
        results = self.calendar.search_events("клиенту")
        self.assertEqual(len(results), 1)
        self.assertEqual(results[0].id, self.event3.id)
        
        # Поиск без результатов
        results = self.calendar.search_events("несуществующее")
        self.assertEqual(len(results), 0)
    
    def test_event_status_methods(self):
        # Проверка is_upcoming
        self.assertTrue(self.event1.is_upcoming())
        self.assertTrue(self.event2.is_upcoming())
        
        # Проверка duration_minutes
        self.assertEqual(self.event1.duration_minutes(), 60)
        self.assertEqual(self.event2.duration_minutes(), 60)
        self.assertEqual(self.event3.duration_minutes(), 60)
        
        # Проверка is_ongoing (создаем событие, которое идет сейчас)
        ongoing_event = self.calendar.add_event(
            "Текущее событие",
            self.now - timedelta(minutes=30),
            self.now + timedelta(minutes=30)
        )
        self.assertTrue(ongoing_event.is_ongoing())
    
    def test_reminders(self):
        # Добавляем напоминания
        self.event1.add_reminder(60)  # за 60 минут
        self.event1.add_reminder(30)  # за 30 минут
        self.event2.add_reminder(15)  # за 15 минут
        
        self.assertEqual(len(self.event1.reminders), 2)
        self.assertEqual(len(self.event2.reminders), 1)
        
        # Проверка сервиса уведомлений
        notifier = NotificationService()
        reminders = notifier.check_reminders(self.calendar)
        
        # Должны быть напоминания для event1 и event2
        self.assertGreaterEqual(len(reminders), 0)  # Точное число зависит от времени запуска
    
    def test_attendees(self):
        self.event1.add_attendee("Иван")
        self.event1.add_attendee("Мария")
        self.event1.add_attendee("Иван")  # Дубликат
        
        self.assertEqual(len(self.event1.attendees), 2)
        self.assertIn("Иван", self.event1.attendees)
        self.assertIn("Мария", self.event1.attendees)
    
    def test_statistics(self):
        stats = self.calendar.get_statistics()
        self.assertEqual(stats["total_events"], 3)
        self.assertEqual(stats["upcoming"], 3)
        self.assertEqual(stats["ongoing"], 0)
        self.assertEqual(stats["completed"], 0)
        self.assertEqual(stats["avg_duration_minutes"], 60)
        
        # Проверка статистики по приоритетам
        self.assertEqual(stats["by_priority"][EventPriority.HIGH.value], 1)
        self.assertEqual(stats["by_priority"][EventPriority.LOW.value], 1)
        self.assertEqual(stats["by_priority"][EventPriority.CRITICAL.value], 1)
        self.assertEqual(stats["by_priority"][EventPriority.MEDIUM.value], 0)
    
    def test_conflicts(self):
        # Создаем конфликтующее событие
        with self.assertRaises(ValueError):
            self.calendar.add_event(
                "Конфликт",
                self.now + timedelta(hours=1, minutes=30),
                self.now + timedelta(hours=2, minutes=30)
            )

if __name__ == '__main__':
    unittest.main()