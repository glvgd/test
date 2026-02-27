import unittest
from main import TaskManager, TaskStatus

class TestToDoList(unittest.TestCase):
    def setUp(self):
        self.manager = TaskManager()
        self.task1 = self.manager.add_task("Купить продукты", "Молоко, хлеб", 2)
        self.task2 = self.manager.add_task("Написать отчет", "Годовой отчет", 3)
        self.task3 = self.manager.add_task("Позвонить маме", priority=1)
    
    def test_create_task(self):
        task = self.manager.add_task("Новая задача", "Описание", 2)
        self.assertEqual(task.title, "Новая задача")
        self.assertEqual(task.description, "Описание")
        self.assertEqual(task.priority, 2)
        self.assertEqual(task.status, TaskStatus.PENDING)
        self.assertIn(task.id, self.manager.tasks)
    
    def test_update_task(self):
        task_id = self.task1.id
        updated = self.manager.update_task(
            task_id,
            title="Обновленный заголовок",
            description="Новое описание",
            priority=3
        )
        self.assertTrue(updated)
        task = self.manager.get_task(task_id)
        self.assertEqual(task.title, "Обновленный заголовок")
        self.assertEqual(task.description, "Новое описание")
        self.assertEqual(task.priority, 3)
    
    def test_delete_task(self):
        task_id = self.task2.id
        initial_count = len(self.manager.tasks)
        deleted = self.manager.delete_task(task_id)
        self.assertTrue(deleted)
        self.assertNotIn(task_id, self.manager.tasks)
        self.assertEqual(len(self.manager.tasks), initial_count - 1)
        
        # Попытка удалить несуществующую задачу
        not_deleted = self.manager.delete_task(999)
        self.assertFalse(not_deleted)
    
    def test_complete_task(self):
        task_id = self.task1.id
        completed = self.manager.mark_task_completed(task_id)
        self.assertTrue(completed)
        task = self.manager.get_task(task_id)
        self.assertEqual(task.status, TaskStatus.COMPLETED)
        self.assertIsNotNone(task.completed_at)
        self.assertGreater(task.completed_at, task.created_at)
    
    def test_tags_functionality(self):
        task_id = self.task1.id
        self.manager.add_tag_to_task(task_id, "важное")
        self.manager.add_tag_to_task(task_id, "покупки")
        self.manager.add_tag_to_task(self.task2.id, "важное")
        
        task = self.manager.get_task(task_id)
        self.assertIn("важное", task.tags)
        self.assertIn("покупки", task.tags)
        self.assertEqual(len(task.tags), 2)
        
        # Проверка уникальности
        self.manager.add_tag_to_task(task_id, "важное")
        self.assertEqual(len(task.tags), 2)
        
        # Поиск по тегам
        important_tasks = self.manager.search_tasks_by_tag("важное")
        self.assertEqual(len(important_tasks), 2)
    
    def test_filtering_and_statistics(self):
        self.manager.add_task("Срочная задача", priority=3)
        self.manager.mark_task_completed(self.task1.id)
        self.manager.mark_task_completed(self.task3.id)
        
        pending = self.manager.get_tasks_by_status(TaskStatus.PENDING)
        completed = self.manager.get_tasks_by_status(TaskStatus.COMPLETED)
        self.assertEqual(len(pending), 2)
        self.assertEqual(len(completed), 2)
        
        high_priority = self.manager.get_tasks_by_priority(3)
        self.assertGreaterEqual(len(high_priority), 1)
        
        stats = self.manager.get_statistics()
        self.assertEqual(stats['total'], 4)
        self.assertEqual(stats['completed'], 2)
        self.assertEqual(stats['completion_rate'], 50.0)

if __name__ == '__main__':
    unittest.main()