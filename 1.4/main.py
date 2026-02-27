from datetime import datetime, timedelta
from typing import List, Dict, Optional
from enum import Enum
import uuid

class EventPriority(Enum):
    LOW = 1
    MEDIUM = 2
    HIGH = 3
    CRITICAL = 4

class EventStatus(Enum):
    SCHEDULED = "scheduled"
    ONGOING = "ongoing"
    COMPLETED = "completed"
    CANCELLED = "cancelled"

class Event:
    def __init__(self, title: str, start_time: datetime, end_time: datetime, 
                 description: str = "", priority: EventPriority = EventPriority.MEDIUM):
        self.id = str(uuid.uuid4())[:8]
        self.title = title
        self.description = description
        self.start_time = start_time
        self.end_time = end_time
        self.priority = priority
        self.status = EventStatus.SCHEDULED
        self.created_at = datetime.now()
        self.updated_at = datetime.now()
        self.location = ""
        self.attendees = []
        self.reminders = []  
        self.tags = []
        self.recurring_rule = None  
    
    def update(self, **kwargs):
        for key, value in kwargs.items():
            if hasattr(self, key):
                setattr(self, key, value)
        self.updated_at = datetime.now()
    
    def add_reminder(self, minutes_before: int):
        reminder_time = self.start_time - timedelta(minutes=minutes_before)
        self.reminders.append(reminder_time)
    
    def add_attendee(self, attendee: str):
        if attendee not in self.attendees:
            self.attendees.append(attendee)
    
    def is_ongoing(self) -> bool:
        now = datetime.now()
        return self.start_time <= now <= self.end_time
    
    def is_upcoming(self) -> bool:
        return datetime.now() < self.start_time
    
    def duration_minutes(self) -> int:
        delta = self.end_time - self.start_time
        return int(delta.total_seconds() / 60)

class Calendar:
    def __init__(self, owner: str):
        self.owner = owner
        self.events: Dict[str, Event] = {}
        self.categories = set()
        self.created_at = datetime.now()
    
    def add_event(self, title: str, start_time: datetime, end_time: datetime,
                  description: str = "", priority: EventPriority = EventPriority.MEDIUM) -> Event:
        
        for event in self.events.values():
            if (start_time < event.end_time and end_time > event.start_time):
                raise ValueError("Event time conflicts with existing event")
        
        event = Event(title, start_time, end_time, description, priority)
        self.events[event.id] = event
        return event
    
    def get_event(self, event_id: str) -> Optional[Event]:
        return self.events.get(event_id)
    
    def update_event(self, event_id: str, **kwargs) -> bool:
        event = self.get_event(event_id)
        if not event:
            return False
        event.update(**kwargs)
        return True
    
    def delete_event(self, event_id: str) -> bool:
        if event_id in self.events:
            del self.events[event_id]
            return True
        return False
    
    def get_events_on_date(self, date: datetime) -> List[Event]:
        result = []
        for event in self.events.values():
            if event.start_time.date() == date.date():
                result.append(event)
        return sorted(result, key=lambda e: e.start_time)
    
    def get_upcoming_events(self, hours: int = 24) -> List[Event]:
        now = datetime.now()
        deadline = now + timedelta(hours=hours)
        
        upcoming = []
        for event in self.events.values():
            if now < event.start_time <= deadline:
                upcoming.append(event)
        
        return sorted(upcoming, key=lambda e: e.start_time)
    
    def get_events_by_priority(self, priority: EventPriority) -> List[Event]:
        return [e for e in self.events.values() if e.priority == priority]
    
    def get_events_by_status(self, status: EventStatus) -> List[Event]:
        return [e for e in self.events.values() if e.status == status]
    
    def search_events(self, query: str) -> List[Event]:
        query = query.lower()
        results = []
        for event in self.events.values():
            if (query in event.title.lower() or 
                query in event.description.lower() or
                query in event.location.lower()):
                results.append(event)
        return results
    
    def get_reminders(self, minutes_before: int = 60) -> List[Event]:
        
        now = datetime.now()
        reminder_time = now + timedelta(minutes=minutes_before)
        
        reminders = []
        for event in self.events.values():
            if (event.status == EventStatus.SCHEDULED and
                event.start_time <= reminder_time and
                event.start_time > now):
                reminders.append(event)
        
        return reminders
    
    def get_conflicts(self, event_id: Optional[str] = None) -> List[List[Event]]:
        
        conflicts = []
        events_list = list(self.events.values())
        
        for i in range(len(events_list)):
            for j in range(i + 1, len(events_list)):
                e1 = events_list[i]
                e2 = events_list[j]
                
                
                if event_id and (e1.id == event_id or e2.id == event_id):
                    continue
                
                if (e1.start_time < e2.end_time and e2.start_time < e1.end_time):
                    conflicts.append([e1, e2])
        
        return conflicts
    
    def get_statistics(self) -> Dict:
        total = len(self.events)
        now = datetime.now()
        
        upcoming = len([e for e in self.events.values() if e.start_time > now])
        ongoing = len([e for e in self.events.values() if e.is_ongoing()])
        completed = len([e for e in self.events.values() if e.end_time < now])
        
       
        if total > 0:
            avg_duration = sum(e.duration_minutes() for e in self.events.values()) / total
        else:
            avg_duration = 0
        
        
        priorities = {
            p.value: len(self.get_events_by_priority(p))
            for p in EventPriority
        }
        
        return {
            "total_events": total,
            "upcoming": upcoming,
            "ongoing": ongoing,
            "completed": completed,
            "avg_duration_minutes": avg_duration,
            "by_priority": priorities
        }

class NotificationService:
    def __init__(self):
        self.notifications_sent = []
    
    def check_reminders(self, calendar: Calendar) -> List[Dict]:
        
        now = datetime.now()
        reminders_to_send = []
        
        for minutes in [60, 30, 15, 5]:  
            events = calendar.get_reminders(minutes)
            for event in events:
                if event.id not in [n["event_id"] for n in self.notifications_sent]:
                    notification = {
                        "event_id": event.id,
                        "event_title": event.title,
                        "minutes_before": minutes,
                        "sent_at": now,
                        "priority": event.priority.value
                    }
                    self.notifications_sent.append(notification)
                    reminders_to_send.append(notification)
        
        return reminders_to_send