from datetime import datetime
from enum import Enum
from typing import List, Dict, Optional

class TaskStatus(Enum):
    PENDING = "pending"
    COMPLETED = "completed"
    IN_PROGRESS = "in_progress"

class Task:
    def __init__(self, title: str, description: str = "", priority: int = 1):
        self.id = id(self)
        self.title = title
        self.description = description
        self.priority = priority
        self.status = TaskStatus.PENDING
        self.created_at = datetime.now()
        self.completed_at = None
        self.tags = []
    
    def mark_completed(self):
        self.status = TaskStatus.COMPLETED
        self.completed_at = datetime.now()
    
    def add_tag(self, tag: str):
        if tag not in self.tags:
            self.tags.append(tag)

class TaskManager:
    def __init__(self):
        self.tasks: Dict[int, Task] = {}
        self.categories = set()
        self._task_counter = 0
    
    def add_task(self, title: str, description: str = "", priority: int = 1) -> Task:
        task = Task(title, description, priority)
        task.id = self._task_counter
        self.tasks[self._task_counter] = task
        self._task_counter += 1
        return task
    
    def get_task(self, task_id: int) -> Optional[Task]:
        return self.tasks.get(task_id)
    
    def update_task(self, task_id: int, **kwargs) -> bool:
        task = self.get_task(task_id)
        if not task:
            return False
        
        for key, value in kwargs.items():
            if hasattr(task, key):
                setattr(task, key, value)
        return True
    
    def delete_task(self, task_id: int) -> bool:
        if task_id in self.tasks:
            del self.tasks[task_id]
            return True
        return False
    
    def mark_task_completed(self, task_id: int) -> bool:
        task = self.get_task(task_id)
        if task:
            task.mark_completed()
            return True
        return False
    
    def get_tasks_by_status(self, status: TaskStatus) -> List[Task]:
        return [task for task in self.tasks.values() if task.status == status]
    
    def get_tasks_by_priority(self, priority: int) -> List[Task]:
        return [task for task in self.tasks.values() if task.priority == priority]
    
    def search_tasks_by_tag(self, tag: str) -> List[Task]:
        return [task for task in self.tasks.values() if tag in task.tags]
    
    def add_tag_to_task(self, task_id: int, tag: str) -> bool:
        task = self.get_task(task_id)
        if task:
            task.add_tag(tag)
            self.categories.add(tag)
            return True
        return False
    
    def get_statistics(self) -> Dict:
        total = len(self.tasks)
        completed = len(self.get_tasks_by_status(TaskStatus.COMPLETED))
        pending = len(self.get_tasks_by_status(TaskStatus.PENDING))
        in_progress = len(self.get_tasks_by_status(TaskStatus.IN_PROGRESS))
        
        return {
            "total": total,
            "completed": completed,
            "pending": pending,
            "in_progress": in_progress,
            "completion_rate": (completed / total * 100) if total > 0 else 0
        }