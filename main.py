from typing import List

import mysql.connector
from mysql.connector import errorcode

connection = mysql.connector.connect(
    host="localhost",
    user="root",
    password="",
)

# Creating a cursor object.... for executing sql queries!!
cursor = connection.cursor()

# query = "CREATE DATABASE library_db"
# cursor.execute(query)
# connection.commit()
# print("Database created successfully.")

query = "USE library_db"
cursor.execute(query)

# query = """
# CREATE TABLE users (
#     user_id INT PRIMARY KEY,
#     name VARCHAR(100),
#     is_admin INT,
#     issued_book_id INT
# )
# """
# cursor.execute(query)
# connection.commit()  # permanently save changes to the db....

# query = "INSERT INTO users (user_id, name, is_admin, issued_book_id) VALUES (%s, %s, %s, %s)"
# values = [
#     (1, "Kitty", 1, None),
#     (2, "KK", 1, None),
#     (3, "BK", 0, None)
# ]
# cursor.executemany(query, values)  # Inserting multiple records....
# connection.commit()
# print(cursor.rowcount, "users inserted.")

# query = """
# CREATE TABLE books (
#     book_id INT PRIMARY KEY,
#     title VARCHAR(100),
#     author VARCHAR(100),
#     available INT
# )
# """
# cursor.execute(query)
# connection.commit()

# query = "INSERT INTO books (book_id, title, author, available) VALUES (%s, %s, %s, %s)"
# values = [
#     (1, "C++", "Robert", 1),
#     (2, "Namal", "Nemrah", 1),
#     (3, "Homefire", "Kamila", 1),
#     (4, "Reluctant", "Mohsin", 1),
#     (5, "Peerekamil", "Umera", 1),
#     (6, "Jannatkaypattay", "Nemrah", 1),
#     (7, "AabeHayat", "Umera", 1),
#     (8, "Mushaf", "Nemrah", 1),
#     (9, "Umraojan", "Mirza", 1),
#     (10, "Kartography", "Kamila", 1)
# ]
# cursor.executemany(query, values)
# connection.commit()
# print(cursor.rowcount, "books inserted.")


class Book:
    def __init__(self, book_id: int, title: str, author: str) -> None:
        self.book_id: int = book_id
        self.title: str = title
        self.author: str = author

    def display(self) -> None:
        print("ID:", self.book_id, "| Title:", self.title, "| Author:", self.author)


class Library:
    def __init__(self) -> None:
        self.books: List[Book] = []
        query = "SELECT book_id, title, author FROM books WHERE available = 1"
        cursor.execute(query)
        rows = cursor.fetchall()
        for book_id, title, author in rows:
            self.books.append(Book(book_id, title, author))

    def view_books(self) -> None:
        print("\n Available Books: ")
        for b in self.books:
            b.display()

    def count_books(self) -> None:
        total: int = len(self.books)
        print("Total available books in library:", total)

    def search_book(self):
        search: str = input("Enter book title to search: ")
        for b in self.books:
            if b.title == search:
                print("Book Found!!")
                b.display()
                return
        print("Book not found!!")


class Admin:
    def __init__(self, user_id: int, name: str) -> None:
        self.user_id: int = user_id
        self.name: str = name

    def add_book(self, library: Library) -> None:
        book_id: int = int(input("Enter Book ID: "))
        title: str = input("Enter Title: ")
        author: str = input("Enter Author: ")

        try:
            query = "INSERT INTO books (book_id, title, author, available) VALUES (%s, %s, %s, %s)"
            values = (book_id, title, author, 1)
            cursor.execute(query, values)
            connection.commit()

            new_book = Book(book_id, title, author)
            library.books.append(new_book)
            print("Book added!!")
        except mysql.connector.Error as err:
            print("Something wrong {}".format(err))

    def remove_book(self, library: Library):
        book_id: int = int(input("Enter Book ID to remove: "))
        for b in library.books:
            if b.book_id == book_id:
                try:
                    query = "DELETE FROM books WHERE book_id = %s"
                    values = (book_id,)
                    cursor.execute(query, values)
                    connection.commit()

                    library.books.remove(b)
                    print("Book removed!!")
                    b.display()
                except mysql.connector.Error as err:
                    print("Something wrong {}".format(err))
                return
        print("Book ID not found.")


class Member:
    def __init__(self, user_id: int, name: str) -> None:
        self.user_id: int = user_id
        self.name: str = name
        self.borrowed: List[Book] = []

    def view_books(self, library: Library) -> None:
        library.view_books()

    def search_book(self, library: Library) -> None:
        library.search_book()

    def borrow_book(self, library: Library):
        title: str = input("Enter title of book to borrow: ")
        for b in library.books:
            if b.title == title:
                try:
                    query = "UPDATE books SET available = %s WHERE book_id = %s"
                    values = (0, b.book_id)
                    cursor.execute(query, values)

                    query = "UPDATE users SET issued_book_id = %s WHERE user_id = %s"
                    values = (b.book_id, self.user_id)
                    cursor.execute(query, values)

                    connection.commit()

                    library.books.remove(b)
                    self.borrowed.append(b)
                    print("Book borrowed:", b.title)
                except mysql.connector.Error as err:
                    print("Something wrong {}".format(err))
                return
        print("Book is not available.")

    def return_book(self, library: Library):
        title: str = input("Enter title of book to return: ")
        for b in self.borrowed:
            if b.title == title:
                try:
                    query = "UPDATE books SET available = %s WHERE book_id = %s"
                    values = (1, b.book_id)
                    cursor.execute(query, values)

                    query = "UPDATE users SET issued_book_id = %s WHERE user_id = %s"
                    values = (None, self.user_id)
                    cursor.execute(query, values)

                    connection.commit()

                    self.borrowed.remove(b)
                    library.books.append(b)
                    print("Book returned:", b.title)
                except mysql.connector.Error as err:
                    print("Something wrong {}".format(err))
                return
        print("You did not borrow this book.")

    def view_my_books(self) -> None:
        print("\n Borrowed Books: ")
        if len(self.borrowed) == 0:
            print("No books borrowed.")
        else:
            for b in self.borrowed:
                b.display()


library = Library()

while True:
    print("\n1. Login")
    print("2. Register New User")
    print("3. Exit")

    choice: str = input("Enter ur choice: ")

    if choice == "1":
        user_id: int = int(input("Enter User ID: "))
        query = "SELECT user_id, name, is_admin, issued_book_id FROM users WHERE user_id = %s"
        values = (user_id,)
        cursor.execute(query, values)
        user = cursor.fetchone()

        if user is None:
            print("User not found.")
        else:
            user_id, name, is_admin, issued_book_id = user
            if is_admin == 1:
                print("Admin Login Successful!! Welcome", name)
                admin = Admin(user_id, name)
                while True:
                    print("\n Admin Menu")
                    print("1. View Books")
                    print("2. Add Book")
                    print("3. Remove Book")
                    print("4. Search Book")
                    print("5. Total Books Count")
                    print("6. Exit!!")

                    sub_choice: str = input("Enter ur choice: ")

                    if sub_choice == "1":
                        library.view_books()
                    elif sub_choice == "2":
                        admin.add_book(library)
                    elif sub_choice == "3":
                        admin.remove_book(library)
                    elif sub_choice == "4":
                        library.search_book()
                    elif sub_choice == "5":
                        library.count_books()
                    elif sub_choice == "6":
                        break
                    else:
                        print("Invalid choice!!")
            else:
                print("User Login Successful!! Welcome", name)
                member = Member(user_id, name)

                if issued_book_id is not None:
                    query = "SELECT book_id, title, author FROM books WHERE book_id = %s"
                    values = (issued_book_id,)
                    cursor.execute(query, values)
                    row = cursor.fetchone()
                    if row is not None:
                        book_id, title, author = row
                        member.borrowed.append(Book(book_id, title, author))

                while True:
                    print("\n User Menu -", member.name)
                    print("1. View Available Books")
                    print("2. Search Book")
                    print("3. Borrow Book")
                    print("4. Return Book")
                    print("5. View Borrowed Books")
                    print("6. Exit!!")

                    sub_choice = input("Enter ur choice: ")

                    if sub_choice == "1":
                        member.view_books(library)
                    elif sub_choice == "2":
                        member.search_book(library)
                    elif sub_choice == "3":
                        member.borrow_book(library)
                    elif sub_choice == "4":
                        member.return_book(library)
                    elif sub_choice == "5":
                        member.view_my_books()
                    elif sub_choice == "6":
                        break
                    else:
                        print("Invalid choice.")

    elif choice == "2":
        user_id = int(input("Enter New User ID: "))
        name: str = input("Enter Name: ")
        is_admin: int = int(input("Is Admin?? (1 for Yes, 0 for No): "))

        try:
            query = "INSERT INTO users (user_id, name, is_admin, issued_book_id) VALUES (%s, %s, %s, %s)"
            values = (user_id, name, is_admin, None)
            cursor.execute(query, values)
            connection.commit()
            print("User registered successfully!!")
        except mysql.connector.Error as e:
            if e.errno == errorcode.ER_DUP_ENTRY:
                print("Same user cannot be inserted again!!!!!!")
            else:
                print("Database error:", e)
    elif choice == "3":
        print("Thank You!!")
        break
    else:
        print("Invalid choice!!")


cursor.close()
connection.close()



# APIS
# JSON

# BASIC FETCHING OF API GET REQUEST |ABSOLUTE BEGINNER LEVEL 

# https://dummyjson.com/docs/comments