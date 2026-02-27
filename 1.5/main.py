from datetime import datetime, timedelta
from typing import List, Dict, Optional
from enum import Enum
import uuid

class PollStatus(Enum):
    DRAFT = "draft"
    ACTIVE = "active"
    CLOSED = "closed"
    CANCELLED = "cancelled"

class VoteType(Enum):
    SINGLE = "single"  
    MULTIPLE = "multiple"  
    RANKED = "ranked"  
class User:
    def __init__(self, username: str, email: str):
        self.id = str(uuid.uuid4())[:8]
        self.username = username
        self.email = email
        self.registered_at = datetime.now()
        self.votes_cast = 0
        self.polls_created = 0
        self.is_verified = False

class Option:
    def __init__(self, text: str):
        self.id = str(uuid.uuid4())[:8]
        self.text = text
        self.votes = 0
        self.voters = []  

class Poll:
    def __init__(self, title: str, question: str, created_by: User,
                 vote_type: VoteType = VoteType.SINGLE,
                 end_time: Optional[datetime] = None):
        self.id = str(uuid.uuid4())[:8]
        self.title = title
        self.question = question
        self.created_by = created_by
        self.created_at = datetime.now()
        self.end_time = end_time or (datetime.now() + timedelta(days=7))
        self.status = PollStatus.DRAFT
        self.vote_type = vote_type
        self.options: List[Option] = []
        self.voters: Dict[str, List[str]] = {}  
        self.total_votes = 0
        self.tags = []
        self.is_anonymous = False
        self.allow_multiple = (vote_type == VoteType.MULTIPLE)
    
    def add_option(self, text: str) -> Option:
        option = Option(text)
        self.options.append(option)
        return option
    
    def remove_option(self, option_id: str) -> bool:
        for i, opt in enumerate(self.options):
            if opt.id == option_id:
                if opt.votes > 0:  
                    return False
                del self.options[i]
                return True
        return False
    
    def start_poll(self):
        self.status = PollStatus.ACTIVE
    
    def close_poll(self):
        self.status = PollStatus.CLOSED
    
    def get_option(self, option_id: str) -> Optional[Option]:
        for opt in self.options:
            if opt.id == option_id:
                return opt
        return None

class VotingSystem:
    def __init__(self):
        self.users: Dict[str, User] = {}
        self.polls: Dict[str, Poll] = {}
        self.closed_polls: Dict[str, Poll] = {}
        self._user_counter = 0
    
    def register_user(self, username: str, email: str) -> User:
        user = User(username, email)
        self.users[user.id] = user
        return user
    
    def create_poll(self, title: str, question: str, created_by: User,
                    vote_type: VoteType = VoteType.SINGLE,
                    end_time: Optional[datetime] = None) -> Poll:
        if created_by.id not in self.users:
            raise ValueError("User not registered")
        
        poll = Poll(title, question, created_by, vote_type, end_time)
        self.polls[poll.id] = poll
        created_by.polls_created += 1
        return poll
    
    def get_poll(self, poll_id: str) -> Optional[Poll]:
        return self.polls.get(poll_id) or self.closed_polls.get(poll_id)
    
    def vote(self, poll_id: str, user_id: str, option_ids: List[str]) -> Dict:
       
        poll = self.get_poll(poll_id)
        user = self.users.get(user_id)
        
        if not poll or not user:
            return {"success": False, "error": "Poll or user not found"}
        
        if poll.status != PollStatus.ACTIVE:
            return {"success": False, "error": "Poll is not active"}
        
        if datetime.now() > poll.end_time:
            poll.status = PollStatus.CLOSED
            return {"success": False, "error": "Poll has ended"}
        
        if user_id in poll.voters:
            return {"success": False, "error": "User has already voted"}
        
        
        if poll.vote_type == VoteType.SINGLE and len(option_ids) != 1:
            return {"success": False, "error": "Single vote requires exactly one option"}
        
        if poll.vote_type == VoteType.MULTIPLE and len(option_ids) < 1:
            return {"success": False, "error": "At least one option required"}
        
        
        valid_options = []
        for opt_id in option_ids:
            opt = poll.get_option(opt_id)
            if opt:
                valid_options.append(opt)
            else:
                return {"success": False, "error": f"Option {opt_id} not found"}
        
        
        poll.voters[user_id] = option_ids
        for opt in valid_options:
            opt.votes += 1
            opt.voters.append(user_id)
        
        poll.total_votes += 1
        user.votes_cast += 1
        
        return {
            "success": True,
            "poll_id": poll_id,
            "user_id": user_id,
            "options": [opt.text for opt in valid_options]
        }
    
    def get_results(self, poll_id: str) -> Dict:
        poll = self.get_poll(poll_id)
        if not poll:
            return {"error": "Poll not found"}
        
        results = {
            "poll_id": poll.id,
            "poll_title": poll.title,
            "question": poll.question,
            "status": poll.status.value,
            "total_votes": poll.total_votes,
            "options": []
        }
        
        for opt in poll.options:
            percentage = (opt.votes / poll.total_votes * 100) if poll.total_votes > 0 else 0
            results["options"].append({
                "id": opt.id,
                "text": opt.text,
                "votes": opt.votes,
                "percentage": round(percentage, 2),
                "voters_count": len(opt.voters)
            })
        

        results["options"].sort(key=lambda x: x["votes"], reverse=True)
        
        return results
    
    def get_user_polls(self, user_id: str) -> List[Poll]:
        user = self.users.get(user_id)
        if not user:
            return []
        
        created = [p for p in self.polls.values() if p.created_by.id == user_id]
        closed = [p for p in self.closed_polls.values() if p.created_by.id == user_id]
        return created + closed
    
    def get_user_votes(self, user_id: str) -> Dict:
        user = self.users.get(user_id)
        if not user:
            return {"error": "User not found"}
        
        votes = []
        for poll in self.polls.values():
            if user_id in poll.voters:
                option_ids = poll.voters[user_id]
                options = [poll.get_option(oid).text for oid in option_ids if poll.get_option(oid)]
                votes.append({
                    "poll_id": poll.id,
                    "poll_title": poll.title,
                    "voted_at": datetime.now(),  
                    "options": options
                })
        
        return {
            "user_id": user_id,
            "username": user.username,
            "total_votes_cast": user.votes_cast,
            "polls_created": user.polls_created,
            "votes": votes
        }
    
    def search_polls(self, query: str) -> List[Poll]:
        query = query.lower()
        results = []
        for poll in list(self.polls.values()) + list(self.closed_polls.values()):
            if (query in poll.title.lower() or 
                query in poll.question.lower()):
                results.append(poll)
        return results
    
    def get_active_polls(self) -> List[Poll]:
        now = datetime.now()
        return [p for p in self.polls.values() 
                if p.status == PollStatus.ACTIVE and p.end_time > now]
    
    def get_expired_polls(self) -> List[Poll]:
        now = datetime.now()
        expired = []
        for poll in self.polls.values():
            if poll.status == PollStatus.ACTIVE and poll.end_time <= now:
                poll.status = PollStatus.CLOSED
                expired.append(poll)
        
        
        for poll in expired:
            del self.polls[poll.id]
            self.closed_polls[poll.id] = poll
        
        return expired
    
    def get_statistics(self) -> Dict:
        
        total_users = len(self.users)
        total_polls = len(self.polls) + len(self.closed_polls)
        active_polls = len(self.get_active_polls())
        total_votes = sum(p.total_votes for p in self.polls.values()) + \
                     sum(p.total_votes for p in self.closed_polls.values())
        
        
        active_users = sorted(
            self.users.values(),
            key=lambda u: u.votes_cast,
            reverse=True
        )[:3]
        
        return {
            "total_users": total_users,
            "total_polls": total_polls,
            "active_polls": active_polls,
            "total_votes_cast": total_votes,
            "avg_votes_per_poll": total_votes / total_polls if total_polls > 0 else 0,
            "top_voters": [(u.username, u.votes_cast) for u in active_users]
        }