# Household Inventory - Django Backend

A Django REST Framework backend for managing household inventory items with multi-user family support.

## Features

- **User Authentication**: JWT-based authentication with registration and login
- **Family Management**: Create families and invite members via invite codes
- **Item Management**: Full CRUD operations for inventory items
- **Categories, Locations, Shops**: Organize items with customizable categories, locations, and shops
- **Search & Filter**: Search items by name, filter by category, location, shop, or date
- **Reports**: Generate summary reports by location, category, shop, or purchase date
- **CSV Import/Export**: Export inventory to CSV or import items from CSV files
- **API Documentation**: Interactive Swagger and ReDoc documentation

## Tech Stack

- Python 3.10+
- Django 5.0+
- Django REST Framework
- PostgreSQL (or SQLite for development)
- JWT Authentication (djangorestframework-simplejwt)

## Project Structure

```
backend/
├── config/                 # Django project settings
│   ├── settings.py
│   ├── urls.py
│   └── wsgi.py
├── apps/
│   ├── accounts/          # User authentication
│   ├── families/          # Family management
│   ├── inventory/         # Items, categories, locations, shops
│   ├── reports/           # Report generation
│   └── csv_handler/       # CSV import/export
├── manage.py
├── requirements.txt
└── .env.example
```

## Quick Start

### 1. Create Virtual Environment

```bash
python3 -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

### 2. Install Dependencies

```bash
pip install -r requirements.txt
```

### 3. Configure Environment

Copy `.env.example` to `.env` and configure your settings:

```bash
cp .env.example .env
```

For development, you can use SQLite by setting `USE_SQLITE=True` in your `.env` file.

### 4. Run Migrations

```bash
python manage.py migrate
```

### 5. Seed Default Data

```bash
python manage.py seed_defaults
```

This creates default categories, locations, and shops.

### 6. Run the Development Server

```bash
python manage.py runserver
```

The API will be available at `http://localhost:8000`

## API Endpoints

### Authentication
- `POST /api/auth/register/` - Register a new user
- `POST /api/auth/login/` - Login and get JWT tokens
- `POST /api/auth/logout/` - Logout
- `POST /api/auth/refresh/` - Refresh access token
- `GET /api/auth/me/` - Get current user profile
- `PUT /api/auth/me/` - Update current user profile

### Families
- `POST /api/families/` - Create a new family
- `GET /api/families/{id}/` - Get family details
- `PUT /api/families/{id}/` - Update family details
- `POST /api/families/join/` - Join a family via invite code
- `GET /api/families/{id}/members/` - List family members

### Items
- `GET /api/items/` - List all items (with filtering and search)
- `POST /api/items/` - Add a new item
- `GET /api/items/{id}/` - Get item details
- `PUT /api/items/{id}/` - Update an item
- `DELETE /api/items/{id}/` - Remove an item
- `PATCH /api/items/{id}/quantity/` - Quick update quantity

### Categories, Locations, Shops
- `GET/POST /api/categories/` - List/create categories
- `GET/PUT/DELETE /api/categories/{id}/` - Category CRUD
- `GET/POST /api/locations/` - List/create locations
- `GET/PUT/DELETE /api/locations/{id}/` - Location CRUD
- `GET/POST /api/shops/` - List/create shops
- `GET/PUT/DELETE /api/shops/{id}/` - Shop CRUD

### Reports
- `GET /api/reports/summary/` - Total items, value, etc.
- `GET /api/reports/by-location/` - Items grouped by location
- `GET /api/reports/by-category/` - Items grouped by category
- `GET /api/reports/by-shop/` - Items grouped by shop
- `GET /api/reports/by-purchase-date/` - Items grouped by purchase date

### CSV Import/Export
- `GET /api/export/csv/` - Export all items to CSV
- `POST /api/import/csv/` - Import items from CSV file

### API Documentation
- `GET /api/docs/` - Swagger UI documentation
- `GET /api/redoc/` - ReDoc documentation

## Query Parameters for Item Listing

- `?search=` - Search by item name or local name
- `?category=` - Filter by category ID
- `?location=` - Filter by location ID
- `?shop=` - Filter by shop ID
- `?purchase_date_from=` - Filter from date (YYYY-MM-DD)
- `?purchase_date_to=` - Filter to date (YYYY-MM-DD)
- `?is_necessity=` - Filter necessity items (true/false)
- `?ordering=` - Sort by field (name, quantity, purchase_date, created_at)

## CSV Format

### Export/Import columns:
```
name,local_name,description,quantity,price,purchase_date,is_necessity,category,location,shop,notes
```

Example:
```csv
name,local_name,description,quantity,price,purchase_date,is_necessity,category,location,shop,notes
"Paper Towels","","Kitchen roll",6,3.50,2026-01-15,true,"Cleaning Supplies","Kitchen","Tesco","Buy in bulk"
"Hoisin Sauce","海鲜酱","Chinese BBQ sauce",2,2.99,2026-02-01,false,"Food & Groceries","Kitchen","Wing Yip",""
```

## PostgreSQL Setup (Production)

1. Create a PostgreSQL database:
```sql
CREATE DATABASE inventory_db;
CREATE USER postgres WITH PASSWORD 'your_password';
GRANT ALL PRIVILEGES ON DATABASE inventory_db TO postgres;
```

2. Update your `.env` file:
```
DB_NAME=inventory_db
DB_USER=postgres
DB_PASSWORD=your_password
DB_HOST=localhost
DB_PORT=5432
USE_SQLITE=False
```

## Running Tests

```bash
python manage.py test
```

## License

MIT License
