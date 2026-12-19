# Library Management System

A REST API-based Library Management System built using Python, Django, and Django REST Framework. The system helps manage books, authors, library members, borrowing records, book returns, overdue fees, and library reports.


## Technologies Used

- Python
- Django
- Django REST Framework (DRF)
- SQLite
- drf-spectacular (Swagger / OpenAPI documentation)


## User Roles and Permissions

The Library Management System uses role-based access control with two application roles:

### 1. Member (USER)

- Can register an account through the public registration API.
- Can log in and access permitted APIs.
- Can view their own borrowing history.
- Can borrow and return books according to the implemented permissions.
- Cannot access librarian-only member management or library administration APIs.

### 2. Librarian (LIBRARIAN)

- Accounts are created by an authorized administrator through Django Admin.
- Can log in using the normal application login.
- Can access librarian-restricted APIs.
- Can view, search, filter, and paginate member records.
- Can retrieve individual member details.
- Can update and delete member accounts, subject to borrowing-history restrictions.
- Can manage library operations according to the assigned permissions.

### Authentication and Authorization

- Users must be authenticated before accessing protected endpoints.
- Librarian-only endpoints require an authenticated account with the `LIBRARIAN` role.
- Normal members cannot access librarian-only endpoints.
- Unauthorized requests are rejected by the API.
- Public registration automatically assigns the `USER` role.
- Users cannot assign themselves the `LIBRARIAN` role through public registration.


## Django Admin Panel

Django Admin provides an interface for authorized administrators to manage application records.


### Admin Capabilities

- Create and manage user accounts.
- Assign the `USER` or `LIBRARIAN` role.
- View and update existing user records.
- Search and filter user accounts.
- Manage registered librarian profiles.


## Features

### Book Management

- Add, retrieve, update, and delete books.
- Manage author information.
- Track total and available book copies.
- Search, filter, and paginate books.

### Member Management

- Self-registration for new members.
- Retrieve all members and individual member details.
- Update member information using PUT and PATCH.
- Delete member accounts, subject to borrowing-history restrictions.
- Search, filter, and paginate member records.

### Borrowing and Returning

- Borrow and issue books.
- Return borrowed books.
- Prevent duplicate active borrowing of the same book by a member
- Maintain borrowing history.
- Check book availability.
- Support librarian book issuance on behalf of registered members.

### Overdue and Late Fee Management

- Calculate overdue days.
- Calculate applicable late fees.
- Check payment requirements before completing a return.
- Maintain borrowing and return status.

### Library Reports

- Access library reports and borrowing-related information.

### API Documentation

Interactive API documentation is available through Swagger UI.


## Project Setup

Follow these steps to run the project locally.

### 1. Clone the Repository

```bash
git clone <your-repository-url>
```

### 2. Navigate to the Project Folder

```bash
cd library_management_system
```

### 3. Create a Virtual Environment

```bash
python -m venv venv
```

### 4. Activate the Virtual Environment

**Windows PowerShell:**

```powershell
.\venv\Scripts\Activate.ps1
```

### 5. Install Dependencies

```bash
pip install -r requirements.txt
```

### 6. Apply Database Migrations

```bash
python manage.py migrate
```

### 7. Start the Development Server

```bash
python manage.py runserver
```


## API Documentation

After starting the server, open Swagger UI:

`http://127.0.0.1:8000/api/docs/`

Use Swagger UI to explore available API endpoints and test requests.

## Project Structure

library_management_system/
│
├── books/
├── users/
├── librarian/
├── library_management_system/
├── manage.py
├── requirements.txt
├── .gitignore
└── README.md


### Creating a Librarian Account (Optional)

To test librarian-specific APIs, follow these steps:

1. Create a Django superuser:

```bash
python manage.py createsuperuser
```

2. Start the server and open Django Admin:

`http://127.0.0.1:8000/admin/`

3. Log in using your superuser credentials.
4. Open **Users** and create a new user with the role `LIBRARIAN`.
5. Open **Librarian Profiles** and create a profile for that user with a unique `card_id`.
6. Log in using the librarian account and test librarian-specific APIs through Swagger UI:

`http://127.0.0.1:8000/api/docs/`

**Note:** Superuser is only required to create the librarian account. Use the librarian account to test librarian-specific APIs.


## Notes

- The project uses SQLite as its development database.
- The local database file is not included in the repository.
- Database tables can be created by running the migration command.
- A new member registration automatically assigns the `USER` role.
- Librarian accounts are created through the Django Admin Panel.
- This project was developed as a backend internship project.

## Running the Project

The project runs locally using Django's development server.
Each user must configure their own local database and accounts.