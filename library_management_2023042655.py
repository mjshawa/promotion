import json
import os
from datetime import datetime
from typing import List, Dict, Optional

# --- Configuration ---
DATA_FILE = 'library_data.json'

# ==============================================================================
# 1. OOP: Book Class (Model)
# ==============================================================================
class Book:
    """
    Represents a single book in the library system.
    """
    def __init__(self, book_id: str, title: str, author: str, year_published: int, 
                 availability: str = "Available", borrower_name: str = "", date_borrowed: str = ""):
        
        self.book_id = book_id
        self.title = title
        self.author = author
        self.year_published = year_published
        self.availability = availability  # "Available" or "Borrowed"
        self.borrower_name = borrower_name
        self.date_borrowed = date_borrowed

    def __str__(self) -> str:
        """String representation for display."""
        return (f"ID: {self.book_id} | Title: {self.title} | Author: {self.author} | "
                f"Year: {self.year_published} | Status: {self.availability}")

    def to_dict(self) -> Dict:
        """Converts the Book object to a dictionary for JSON serialization."""
        return {
            "book_id": self.book_id,
            "title": self.title,
            "author": self.author,
            "year_published": self.year_published,
            "availability": self.availability,
            "borrower_name": self.borrower_name,
            "date_borrowed": self.date_borrowed
        }

    @classmethod
    def from_dict(cls, data: Dict) -> 'Book':
        """Creates a Book object from a dictionary (e.g., loaded from JSON)."""
        return cls(**data)

# ==============================================================================
# 2. OOP: Library Class (Controller/Manager)
# ==============================================================================
class Library:
    """
    Manages the collection of books, file operations, and core library logic.
    """
    def __init__(self, data_file: str):
        self.data_file = data_file
        self.books: List[Book] = self._load_books()

    # --- File Handling (Requirement 4) ---
    def _load_books(self) -> List[Book]:
        """Loads book data from the JSON file."""
        if not os.path.exists(self.data_file):
            return []
        try:
            with open(self.data_file, 'r') as f:
                data = json.load(f)
                # Convert list of dictionaries back to list of Book objects
                return [Book.from_dict(d) for d in data]
        except json.JSONDecodeError:
            print(f"⚠️ Error decoding JSON from {self.data_file}. Starting with empty library.")
            return []
        except Exception as e:
            print(f"⚠️ An error occurred while loading data: {e}. Starting with empty library.")
            return []

    def _save_books(self):
        """Saves the current list of Book objects to the JSON file."""
        try:
            # Convert list of Book objects to list of dictionaries for JSON
            data = [book.to_dict() for book in self.books]
            with open(self.data_file, 'w') as f:
                json.dump(data, f, indent=4)
        except Exception as e:
            print(f"Error saving data to file: {e}")

    # --- Core Functionalities (Requirements 1 - 6) ---

    # 1. ADD BOOK RECORD
    def add_book(self, book: Book) -> bool:
        """Adds a new book and saves the changes."""
        if self.find_book(book.book_id, search_type='id'):
            print(f"Book with ID {book.book_id} already exists.")
            return False
        self.books.append(book)
        self._save_books()
        print(f"Book '{book.title}' added successfully.")
        return True

    # 2. VIEW ALL BOOKS
    def view_all_books(self):
        """Displays all books in a formatted table."""
        if not self.books:
            print("\nThe library is currently empty.")
            return

        print("\n" + "="*80)
        print(f"{'ID':<6} | {'Title':<30} | {'Author':<20} | {'Year':<6} | {'Status':<10} | Borrower")
        print("="*80)
        
        for book in self.books:
            borrower_info = ""
            if book.availability == "Borrowed":
                borrower_info = f"({book.borrower_name} on {book.date_borrowed})"
            
            print(f"{book.book_id:<6} | {book.title:<30} | {book.author:<20} | {book.year_published:<6} | {book.availability:<10} | {borrower_info}")

        print("="*80)

    # 3. SEARCH BOOK BY ID OR TITLE
    def find_book(self, query: str, search_type: str = 'id') -> Optional[Book]:
        """Finds a book by ID or title (case-insensitive partial match for title)."""
        query = str(query).strip().lower()

        for book in self.books:
            if search_type == 'id' and book.book_id.lower() == query:
                return book
            elif search_type == 'title' and query in book.title.lower():
                return book
        return None

    def search_book(self, query: str):
        """Allows librarian to search for and display a book."""
        # Check if the query looks like an ID (e.g., pure digits or specific pattern)
        if query.isdigit() or (len(query) < 10 and query.isalnum()): 
            book = self.find_book(query, search_type='id')
            if book:
                print("\n" + "="*40)
                print("Book Found by ID:")
                print(book)
                if book.availability == "Borrowed":
                    print(f"   Borrowed by: **{book.borrower_name}** on {book.date_borrowed}")
                print("="*40)
                return
        
        # Search by Title
        book = self.find_book(query, search_type='title')
        if book:
            print("\n" + "="*40)
            print("Book Found by Title (First Match):")
            print(book)
            if book.availability == "Borrowed":
                print(f"   Borrowed by: **{book.borrower_name}** on {book.date_borrowed}")
            print("="*40)
            return

        print(f"No book found with ID or Title matching: '{query}'")

    # 4. BORROW BOOK
    def borrow_book(self, book_id: str, borrower_name: str) -> bool:
        """Changes a book's status to 'Borrowed' and records details."""
        book = self.find_book(book_id, search_type='id')
        if not book:
            print(f"Book with ID {book_id} not found.")
            return False

        if book.availability == "Borrowed":
            print(f"⚠️ Book '{book.title}' is already borrowed by {book.borrower_name}.")
            return False

        # Update details
        book.availability = "Borrowed"
        book.borrower_name = borrower_name
        book.date_borrowed = datetime.now().strftime("%Y-%m-%d")
        self._save_books()
        print(f"Book '{book.title}' successfully borrowed by **{borrower_name}**.")
        return True

    # 5. RETURN BOOK
    def return_book(self, book_id: str) -> bool:
        """Updates a book's status back to 'Available' and clears borrower details."""
        book = self.find_book(book_id, search_type='id')
        if not book:
            print(f"Book with ID {book_id} not found.")
            return False

        if book.availability == "Available":
            print(f"⚠️ Book '{book.title}' is already marked as available.")
            return False

        # Update details
        borrower_info = f"Previously borrowed by {book.borrower_name} on {book.date_borrowed}."
        book.availability = "Available"
        book.borrower_name = ""
        book.date_borrowed = ""
        self._save_books()
        print(f"Book '{book.title}' successfully returned. {borrower_info}")
        return True

    # 6. BONUS FEATURE: DELETE BOOK
    def delete_book(self, query: str) -> bool:
        """Deletes a book record by ID or Title (case-insensitive exact match for title)."""
        query = query.strip().lower()
        
        # Prioritize ID search
        for i, book in enumerate(self.books):
            if book.book_id.lower() == query:
                deleted_book = self.books.pop(i)
                self._save_books()
                print(f"Book '{deleted_book.title}' (ID: {deleted_book.book_id}) successfully deleted.")
                return True
        
        # Search by exact Title match
        for i, book in enumerate(self.books):
            if book.title.lower() == query:
                deleted_book = self.books.pop(i)
                self._save_books()
                print(f"Book '{deleted_book.title}' (ID: {deleted_book.book_id}) successfully deleted.")
                return True

        print(f"No book found with ID or Title matching: '{query}' for deletion.")
        return False

# ==============================================================================
# 3. Main Application Logic & Menu System (Functions & Frontend)
# ==============================================================================

# Global instance of the Library manager
library_manager = Library(DATA_FILE)

def display_menu():
    """Displays the main menu."""
    print("\n" + "="*45)
    print("==== ROCKVIEW LIBRARY MANAGEMENT SYSTEM ====")
    print("="*45)
    print("1. Add Book")
    print("2. View All Books")
    print("3. Search Book (by using ID or Title)")
    print("4. Borrow Book")
    print("5. Return Book")
    print("6. Delete Book")
    print("7. Exit")
    print("-" * 45)

def get_valid_input(prompt: str, data_type: type = str, error_message: str = "Invalid input. Please try again."):
    """Helper function to handle invalid input gracefully."""
    while True:
        try:
            user_input = input(prompt).strip()
            if data_type == int:
                return int(user_input)
            elif data_type == str and not user_input:
                raise ValueError("Input cannot be empty.")
            return user_input
        except ValueError as e:
            print(f" {error_message} {e if str(e) else ''}")
        except EOFError:
            print("\nOperation cancelled.")
            return None


def handle_add_book():
    """Handles user input for adding a new book."""
    print("\n--- + Add New Book ---")
    book_id = get_valid_input("Enter Book ID (e.g., B001): ", str, "Book ID must be a non-empty string.")
    if not book_id: return

    title = get_valid_input("Enter Title: ", str, "Title must be a non-empty string.")
    if not title: return

    author = get_valid_input("Enter Author: ", str, "Author must be a non-empty string.")
    if not author: return

    year = get_valid_input("Enter Year Published: ", int, "Year must be a number.")
    if not year: return
    
    # Availability defaults to "Available" on creation

    new_book = Book(
        book_id=book_id,
        title=title,
        author=author,
        year_published=year,
        availability="Available"
    )
    library_manager.add_book(new_book)

def handle_search_book():
    """Handles user input for searching a book."""
    print("\n--- Search Book ---")
    query = get_valid_input("Enter Book ID or Title to search: ", str, "Search query must be a non-empty string.")
    if query:
        library_manager.search_book(query)

def handle_borrow_book():
    """Handles user input for borrowing a book."""
    print("\n--- Borrow Book ---")
    book_id = get_valid_input("Enter Book ID to borrow: ", str, "Book ID must be a non-empty string.")
    if not book_id: return

    borrower_name = get_valid_input("Enter Borrower's Name: ", str, "Borrower name must be a non-empty string.")
    if not borrower_name: return

    library_manager.borrow_book(book_id, borrower_name)

def handle_return_book():
    """Handles user input for returning a book."""
    print("\n--- Return Book ---")
    book_id = get_valid_input("Enter Book ID to return: ", str, "Book ID must be a non-empty string.")
    if book_id:
        library_manager.return_book(book_id)

def handle_delete_book():
    """Handles user input for deleting a book."""
    print("\n--- Delete Book (BONUS) ---")
    query = get_valid_input("Enter Book ID or exact Title to delete: ", str, "Query must be a non-empty string.")
    if query:
        library_manager.delete_book(query)

def main():
    """The main function to run the application loop."""
    while True:
        display_menu()
        choice = get_valid_input("Enter your choice: ", int, "Choice must be a number between 1 and 7.")
        
        if choice is None: # For EOF handling
            continue

        if choice == 1:
            handle_add_book()
        elif choice == 2:
            library_manager.view_all_books()
        elif choice == 3:
            handle_search_book()
        elif choice == 4:
            handle_borrow_book()
        elif choice == 5:
            handle_return_book()
        elif choice == 6:
            handle_delete_book() # Bonus Feature
        elif choice == 7:
            print("\nThank you for using the Rockview Library Management System. Goodbye/Come back again")
            break
        else:
            print("Invalid choice. Please enter a number between 1 and 7.")

# Entry point of the program
if __name__ == "__main__":
    main()
