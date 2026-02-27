from datetime import datetime, timedelta
from typing import List, Dict, Optional
from enum import Enum

class BookStatus(Enum):
    AVAILABLE = "available"
    BORROWED = "borrowed"
    RESERVED = "reserved"
    DAMAGED = "damaged"

class Book:
    def __init__(self, isbn: str, title: str, author: str, year: int):
        self.isbn = isbn
        self.title = title
        self.author = author
        self.year = year
        self.status = BookStatus.AVAILABLE
        self.added_at = datetime.now()
        self.times_borrowed = 0
        self.current_borrower = None
        self.due_date = None

class Reader:
    def __init__(self, name: str, email: str, phone: str):
        self.id = id(self)
        self.name = name
        self.email = email
        self.phone = phone
        self.registered_at = datetime.now()
        self.borrowed_books: Dict[str, datetime] = {}  
        self.borrowing_history: List[str] = []  
        self.fines = 0.0
        self.is_active = True

class Library:
    def __init__(self, name: str):
        self.name = name
        self.books: Dict[str, Book] = {}  
        self.readers: Dict[int, Reader] = {}  
        self._reader_counter = 0
        self.loan_period_days = 14
        self.fine_per_day = 1.0  
    
    def add_book(self, isbn: str, title: str, author: str, year: int) -> Book:
        if isbn in self.books:
            raise ValueError(f"Book with ISBN {isbn} already exists")
        book = Book(isbn, title, author, year)
        self.books[isbn] = book
        return book
    
    def remove_book(self, isbn: str) -> bool:
        if isbn in self.books:
            book = self.books[isbn]
            if book.status == BookStatus.BORROWED:
                return False 
            del self.books[isbn]
            return True
        return False
    
    def register_reader(self, name: str, email: str, phone: str) -> Reader:
        reader = Reader(name, email, phone)
        reader.id = self._reader_counter
        self.readers[self._reader_counter] = reader
        self._reader_counter += 1
        return reader
    
    def unregister_reader(self, reader_id: int) -> bool:
        if reader_id in self.readers:
            reader = self.readers[reader_id]
            if len(reader.borrowed_books) > 0:
                return False  
            reader.is_active = False
            return True
        return False
    
    def borrow_book(self, isbn: str, reader_id: int) -> bool:
        book = self.books.get(isbn)
        reader = self.readers.get(reader_id)
        
        if not book or not reader:
            return False
        
        if book.status != BookStatus.AVAILABLE:
            return False
        
        if not reader.is_active:
            return False
        
        if len(reader.borrowed_books) >= 5:  
            return False
        
        due_date = datetime.now() + timedelta(days=self.loan_period_days)
        
        book.status = BookStatus.BORROWED
        book.current_borrower = reader_id
        book.due_date = due_date
        book.times_borrowed += 1
        
        reader.borrowed_books[isbn] = due_date
        reader.borrowing_history.append(isbn)
        
        return True
    
    def return_book(self, isbn: str, reader_id: int) -> Dict:
        book = self.books.get(isbn)
        reader = self.readers.get(reader_id)
        
        if not book or not reader:
            return {"success": False, "fine": 0}
        
        if book.current_borrower != reader_id:
            return {"success": False, "fine": 0}
        
        
        fine = 0
        if book.due_date and datetime.now() > book.due_date:
            days_overdue = (datetime.now() - book.due_date).days
            fine = days_overdue * self.fine_per_day
            reader.fines += fine
        
        book.status = BookStatus.AVAILABLE
        book.current_borrower = None
        book.due_date = None
        
        if isbn in reader.borrowed_books:
            del reader.borrowed_books[isbn]
        
        return {"success": True, "fine": fine}
    
    def search_books(self, query: str) -> List[Book]:
        """Поиск книг по названию или автору"""
        query = query.lower()
        results = []
        for book in self.books.values():
            if (query in book.title.lower() or 
                query in book.author.lower()):
                results.append(book)
        return results
    
    def get_available_books(self) -> List[Book]:
        return [book for book in self.books.values() 
                if book.status == BookStatus.AVAILABLE]
    
    def get_borrowed_books(self) -> List[Book]:
        return [book for book in self.books.values() 
                if book.status == BookStatus.BORROWED]
    
    def get_overdue_books(self) -> List[Book]:
        now = datetime.now()
        overdue = []
        for book in self.books.values():
            if (book.status == BookStatus.BORROWED and 
                book.due_date and now > book.due_date):
                overdue.append(book)
        return overdue
    
    def get_reader_books(self, reader_id: int) -> List[Book]:
        reader = self.readers.get(reader_id)
        if not reader:
            return []
        
        books = []
        for isbn in reader.borrowed_books.keys():
            if isbn in self.books:
                books.append(self.books[isbn])
        return books
    
    def get_statistics(self) -> Dict:
        total_books = len(self.books)
        available = len(self.get_available_books())
        borrowed = len(self.get_borrowed_books())
        overdue = len(self.get_overdue_books())
        active_readers = len([r for r in self.readers.values() if r.is_active])
        
        
        popular = sorted(
            self.books.values(),
            key=lambda b: b.times_borrowed,
            reverse=True
        )[:3]
        
        return {
            "total_books": total_books,
            "available_books": available,
            "borrowed_books": borrowed,
            "overdue_books": overdue,
            "active_readers": active_readers,
            "total_fines": sum(r.fines for r in self.readers.values()),
            "popular_books": [(b.title, b.times_borrowed) for b in popular]
        }