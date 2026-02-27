import unittest
from datetime import datetime, timedelta
from main import Library, BookStatus

class TestLibrary(unittest.TestCase):
    def setUp(self):
        self.library = Library("City Library")
        
        # Добавляем книги
        self.book1 = self.library.add_book(
            "978-5-699-12007-9", 
            "Война и мир", 
            "Лев Толстой", 
            1869
        )
        self.book2 = self.library.add_book(
            "978-5-699-20237-9",
            "Преступление и наказание",
            "Федор Достоевский",
            1866
        )
        
        # Регистрируем читателей
        self.reader1 = self.library.register_reader(
            "Иван Петров",
            "ivan@email.com",
            "+7-999-123-45-67"
        )
        self.reader2 = self.library.register_reader(
            "Мария Сидорова",
            "maria@email.com",
            "+7-999-765-43-21"
        )
    
    def test_add_book(self):
        book = self.library.add_book(
            "978-5-699-12345-6",
            "Анна Каренина",
            "Лев Толстой",
            1877
        )
        self.assertEqual(book.isbn, "978-5-699-12345-6")
        self.assertEqual(book.title, "Анна Каренина")
        self.assertEqual(book.author, "Лев Толстой")
        self.assertEqual(book.year, 1877)
        self.assertEqual(book.status, BookStatus.AVAILABLE)
        self.assertIn(book.isbn, self.library.books)
        
        # Проверка добавления дубликата
        with self.assertRaises(ValueError):
            self.library.add_book(
                "978-5-699-12345-6",
                "Дубликат",
                "Автор",
                2000
            )
    
    def test_remove_book(self):
        # Удаление доступной книги
        removed = self.library.remove_book(self.book1.isbn)
        self.assertTrue(removed)
        self.assertNotIn(self.book1.isbn, self.library.books)
        
        # Попытка удалить несуществующую книгу
        removed = self.library.remove_book("invalid-isbn")
        self.assertFalse(removed)
        
        # Попытка удалить выданную книгу
        self.library.borrow_book(self.book2.isbn, self.reader1.id)
        removed = self.library.remove_book(self.book2.isbn)
        self.assertFalse(removed)  # Не должна удалиться
        self.assertIn(self.book2.isbn, self.library.books)
    
    def test_register_reader(self):
        reader = self.library.register_reader(
            "Петр Иванов",
            "petr@email.com",
            "+7-999-111-22-33"
        )
        self.assertEqual(reader.name, "Петр Иванов")
        self.assertEqual(reader.email, "petr@email.com")
        self.assertEqual(reader.phone, "+7-999-111-22-33")
        self.assertIn(reader.id, self.library.readers)
        self.assertTrue(reader.is_active)
        self.assertEqual(len(reader.borrowed_books), 0)
    
    def test_borrow_book(self):
        # Успешная выдача
        result = self.library.borrow_book(self.book1.isbn, self.reader1.id)
        self.assertTrue(result)
        
        # Проверка статуса книги
        book = self.library.books[self.book1.isbn]
        self.assertEqual(book.status, BookStatus.BORROWED)
        self.assertEqual(book.current_borrower, self.reader1.id)
        self.assertIsNotNone(book.due_date)
        
        # Проверка у читателя
        self.assertIn(self.book1.isbn, self.reader1.borrowed_books)
        self.assertIn(self.book1.isbn, self.reader1.borrowing_history)
        
        # Попытка взять уже выданную книгу
        result = self.library.borrow_book(self.book1.isbn, self.reader2.id)
        self.assertFalse(result)
        
        # Проверка лимита книг
        for i in range(5):  # Пытаемся выдать 5 книг (лимит 5)
            isbn = f"test-isbn-{i}"
            self.library.add_book(isbn, f"Book {i}", "Author", 2000)
            self.library.borrow_book(isbn, self.reader1.id)
        
        # Шестая книга не должна выдаться
        self.library.add_book("extra-isbn", "Extra Book", "Author", 2000)
        result = self.library.borrow_book("extra-isbn", self.reader1.id)
        self.assertFalse(result)
    
    def test_return_book(self):
        # Выдаем книгу
        self.library.borrow_book(self.book1.isbn, self.reader1.id)
        
        # Возвращаем вовремя
        result = self.library.return_book(self.book1.isbn, self.reader1.id)
        self.assertTrue(result["success"])
        self.assertEqual(result["fine"], 0)
        
        # Проверка статуса после возврата
        book = self.library.books[self.book1.isbn]
        self.assertEqual(book.status, BookStatus.AVAILABLE)
        self.assertIsNone(book.current_borrower)
        self.assertIsNone(book.due_date)
        
        # Проверка у читателя
        self.assertNotIn(self.book1.isbn, self.reader1.borrowed_books)
    
    def test_overdue_fine(self):
        # Выдаем книгу
        self.library.borrow_book(self.book1.isbn, self.reader1.id)
        
        # Искусственно устанавливаем просрочку
        book = self.library.books[self.book1.isbn]
        book.due_date = datetime.now() - timedelta(days=5)
        
        # Возвращаем с просрочкой
        result = self.library.return_book(self.book1.isbn, self.reader1.id)
        self.assertTrue(result["success"])
        self.assertGreater(result["fine"], 0)
        self.assertEqual(result["fine"], 5 * self.library.fine_per_day)
        self.assertGreater(self.reader1.fines, 0)
    
    def test_search_books(self):
        # Поиск по названию
        results = self.library.search_books("война")
        self.assertEqual(len(results), 1)
        self.assertEqual(results[0].isbn, self.book1.isbn)
        
        # Поиск по автору
        results = self.library.search_books("достоевский")
        self.assertEqual(len(results), 1)
        self.assertEqual(results[0].isbn, self.book2.isbn)
        
        # Поиск без результатов
        results = self.library.search_books("несуществующая")
        self.assertEqual(len(results), 0)
    
    def test_get_available_and_borrowed(self):
        available = self.library.get_available_books()
        self.assertEqual(len(available), 2)
        
        # Выдаем книгу
        self.library.borrow_book(self.book1.isbn, self.reader1.id)
        
        available = self.library.get_available_books()
        borrowed = self.library.get_borrowed_books()
        
        self.assertEqual(len(available), 1)
        self.assertEqual(len(borrowed), 1)
        self.assertEqual(borrowed[0].isbn, self.book1.isbn)
    
    def test_statistics(self):
        # Начальная статистика
        stats = self.library.get_statistics()
        self.assertEqual(stats["total_books"], 2)
        self.assertEqual(stats["available_books"], 2)
        self.assertEqual(stats["borrowed_books"], 0)
        self.assertEqual(stats["active_readers"], 2)
        
        # Выдаем книгу
        self.library.borrow_book(self.book1.isbn, self.reader1.id)
        
        stats = self.library.get_statistics()
        self.assertEqual(stats["available_books"], 1)
        self.assertEqual(stats["borrowed_books"], 1)
        self.assertEqual(stats["popular_books"][0][0], self.book1.title)
        self.assertEqual(stats["popular_books"][0][1], 1)

if __name__ == '__main__':
    unittest.main()