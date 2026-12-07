# Library Management System (Python + MySQL)

A command-line Library Management System built with Python and MySQL using `mysql-connector-python`. It supports role-based access for administrators and members, in-memory book caching synced with MySQL tables, and basic user registration.

## Features

- **User Authentication and Registration**: Log in with an existing `user_id` or register a new user with an admin or member role (`is_admin` set to `1` or `0`). Duplicate `user_id` entries are caught and reported.
- **Admin Operations**:
  - View available books
  - Add new books to the database and active library list
  - Remove books from the database and active library list by ID
  - Search books by exact title
  - Count total available books
- **Member Operations**:
  - View available books
  - Search books by exact title
  - Borrow an available book (updates `books.available` to `0` and sets `users.issued_book_id`)
  - Return a borrowed book (updates `books.available` to `1` and resets `users.issued_book_id` to `NULL`)
  - View currently borrowed books (loads existing `issued_book_id` on login)

## Prerequisites

- Python 3.8 or higher
- MySQL Server running locally
- `mysql-connector-python` package

Install the MySQL connector dependency:

```bash
pip install mysql-connector-python
```
