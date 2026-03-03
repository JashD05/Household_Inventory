# Household Inventory - Architecture & Design Plan

## 1. Project Overview

A household inventory management application for families to track items, their quantities, purchase dates, categories, and shops. The app supports multi-user authentication, CRUD operations, search, reporting, and CSV import/export.

**Tech Stack:**
- **Frontend**: Flutter (single codebase for Web, iOS, Android)
- **Backend**: Python / Django REST Framework
- **Database**: PostgreSQL / SQLite (development)
- **Authentication**: Django built-in auth + JWT tokens

---

## 2. Change Log

| Date | Change | Status |
|------|--------|--------|
| 2026-02-26 | Initial project setup and core implementation | ✅ Completed |
| 2026-02-28 | Added automatic translation feature using deep-translator | ✅ Completed |
| 2026-02-28 | Renamed `is_necessity` to `is_daily_use` | ✅ Completed |
| 2026-03-01 | **Remove Location functionality** | 📋 Planned |
| 2026-03-01 | **Aggregate inventory display by name+category** | 📋 Planned |
| 2026-03-01 | **Fix auto-categorization logic** | 📋 Planned |

---

## 3. Pending Refactoring Tasks

### 3.1 Remove Location Functionality
**Status:** 📋 Planned

The location feature is being removed to simplify the application.

**Backend Changes Required:**
- [ ] Remove `Location` model from [`backend/apps/inventory/models.py`](backend/apps/inventory/models.py)
- [ ] Remove `location` field from `Item` model
- [ ] Remove `LocationSerializer` from [`backend/apps/inventory/serializers.py`](backend/apps/inventory/serializers.py)
- [ ] Remove `location` from `ItemSerializer` fields
- [ ] Remove location views and URLs from [`backend/apps/inventory/views.py`](backend/apps/inventory/views.py) and [`backend/apps/inventory/urls.py`](backend/apps/inventory/urls.py)
- [ ] Remove location from report endpoints in [`backend/apps/reports/views.py`](backend/apps/reports/views.py)
- [ ] Remove location from CSV handlers in [`backend/apps/csv_handler/views.py`](backend/apps/csv_handler/views.py)
- [ ] Create and run migration to drop location tables and fields
- [ ] Update seed command to remove default locations

**Frontend Changes Required:**
- [ ] Remove [`inventory_app/lib/models/location.dart`](inventory_app/lib/models/location.dart)
- [ ] Remove `locationId`, `locationName` from [`inventory_app/lib/models/item.dart`](inventory_app/lib/models/item.dart)
- [ ] Remove location imports and logic from [`inventory_app/lib/providers/inventory_provider.dart`](inventory_app/lib/providers/inventory_provider.dart)
- [ ] Remove location filter UI from [`inventory_app/lib/screens/items/items_list_screen.dart`](inventory_app/lib/screens/items/items_list_screen.dart)
- [ ] Remove location dropdown from [`inventory_app/lib/screens/items/add_edit_item_screen.dart`](inventory_app/lib/screens/items/add_edit_item_screen.dart)
- [ ] Remove location display from [`inventory_app/lib/screens/items/item_detail_screen.dart`](inventory_app/lib/screens/items/item_detail_screen.dart)
- [ ] Remove location-related reports from [`inventory_app/lib/screens/reports/reports_screen.dart`](inventory_app/lib/screens/reports/reports_screen.dart)
- [ ] Remove location API calls from [`inventory_app/lib/services/api_service.dart`](inventory_app/lib/services/api_service.dart)

### 3.2 Aggregate Inventory Display
**Status:** 📋 Planned

Group identical items by name and category, displaying summed quantity instead of individual rows.

**Implementation Approach:**
- [ ] **Backend:** Add aggregation endpoint or modify list endpoint to support grouping
- [ ] **Backend:** Create `ItemAggregateSerializer` with fields: `name`, `category`, `total_quantity`, `item_ids`
- [ ] **Frontend:** Modify items list to display aggregated view by default
- [ ] **Frontend:** Add toggle to switch between aggregated and detailed view
- [ ] **Frontend:** Update search/filter to work with aggregated data

**Database Query Example:**
```python
from django.db.models import Sum

Item.objects.filter(family=family).values('name', 'category').annotate(
    total_quantity=Sum('quantity'),
    item_count=Count('id')
).order_by('name')
```

### 3.3 Fix Auto-Categorization
**Status:** 📋 Planned

Items should automatically be assigned a category based on their name/attributes.

**Implementation Approach:**
- [ ] Create keyword-to-category mapping table or configuration
- [ ] Add auto-categorization logic in `Item.save()` method
- [ ] Support manual override - user-selected category takes precedence
- [ ] Add categorization rules for common items

**Example Auto-Categorization Rules:**
```python
CATEGORY_KEYWORDS = {
    'Food & Groceries': ['milk', 'bread', 'rice', 'flour', 'sugar', 'oil', 'salt'],
    'Cleaning Supplies': ['soap', 'detergent', 'bleach', 'towel', 'sponge'],
    'Toiletries': ['shampoo', 'toothpaste', 'lotion', 'cream'],
    'Electronics': ['cable', 'charger', 'battery', 'phone', 'laptop'],
    # ... more mappings
}

def auto_categorize(item_name):
    name_lower = item_name.lower()
    for category, keywords in CATEGORY_KEYWORDS.items():
        if any(keyword in name_lower for keyword in keywords):
            return category
    return 'Other'
```

---

## 4. Documentation Protocol

After every feature implementation or modification, the following must be updated:

1. **This Architecture Plan** (`plans/architecture-plan.md`):
   - Add entry to Change Log table
   - Update relevant sections (API endpoints, database schema, etc.)
   - Mark tasks as completed in pending tasks section

2. **README Files**:
   - Update [`backend/README.md`](backend/README.md) for backend changes
   - Update [`inventory_app/README.md`](inventory_app/README.md) for frontend changes

3. **Code Comments**:
   - Add/update docstrings for new/modified functions
   - Document any breaking changes or deprecations

---

## 5. System Architecture

```mermaid
graph TB
    subgraph Clients
        A[Flutter Web App]
        B[Flutter iOS App]
        C[Flutter Android App]
    end

    subgraph Backend
        D[Django REST Framework API]
        E[Authentication - JWT]
        F[CSV Import/Export Service]
        G[Report Generation Service]
    end

    subgraph Database
        H[PostgreSQL]
    end

    A --> D
    B --> D
    C --> D
    D --> E
    D --> F
    D --> G
    D --> H
```

---

## 3. Database Schema

### Entity Relationship Diagram

```mermaid
erDiagram
    USER ||--o{ ITEM : owns
    USER ||--o{ FAMILY : belongs_to
    FAMILY ||--o{ USER : has_members
    CATEGORY ||--o{ ITEM : categorizes
    LOCATION ||--o{ ITEM : stores
    SHOP ||--o{ ITEM : purchased_from

    USER {
        int id PK
        string username
        string email
        string password_hash
        string first_name
        string last_name
        int family_id FK
        string role
        datetime created_at
        datetime updated_at
    }

    FAMILY {
        int id PK
        string name
        string invite_code
        datetime created_at
    }

    ITEM {
        int id PK
        string name
        string local_name
        string description
        int quantity
        decimal price
        date purchase_date
        string notes
        bool is_necessity
        int category_id FK
        int location_id FK
        int shop_id FK
        int family_id FK
        int added_by_id FK
        datetime created_at
        datetime updated_at
    }

    CATEGORY {
        int id PK
        string name
        string icon
        bool is_default
        int family_id FK
        datetime created_at
    }

    LOCATION {
        int id PK
        string name
        string description
        bool is_default
        int family_id FK
        datetime created_at
    }

    SHOP {
        int id PK
        string name
        string address
        string website
        bool is_default
        int family_id FK
        datetime created_at
    }
```

### Default Categories (Predefined)
| Category | Icon |
|----------|------|
| Food & Groceries | 🍎 |
| Cleaning Supplies | 🧹 |
| Toiletries | 🧴 |
| Electronics | 💻 |
| Furniture | 🪑 |
| Clothing | 👕 |
| Kitchen Items | 🍳 |
| Tools & Hardware | 🔧 |
| Medicine & Health | 💊 |
| Stationery | ✏️ |
| Other | 📦 |

### Default Locations (Predefined)
| Location |
|----------|
| Kitchen |
| Living Room |
| Bedroom |
| Bathroom |
| Garage |
| Garden/Outdoor |
| Storage Room |
| Office |
| Other |

### Default Shops (Predefined)
| Shop |
|------|
| Amazon |
| Tesco |
| Sainsburys |
| Asda |
| Argos |
| IKEA |
| Other |

---

## 4. REST API Design

### Authentication Endpoints
| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/api/auth/register/` | Register new user |
| POST | `/api/auth/login/` | Login and get JWT token |
| POST | `/api/auth/refresh/` | Refresh JWT token |
| POST | `/api/auth/logout/` | Logout and invalidate token |
| GET | `/api/auth/me/` | Get current user profile |
| PUT | `/api/auth/me/` | Update current user profile |

### Family Endpoints
| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/api/families/` | Create a new family |
| GET | `/api/families/{id}/` | Get family details |
| PUT | `/api/families/{id}/` | Update family details |
| POST | `/api/families/join/` | Join a family via invite code |
| GET | `/api/families/{id}/members/` | List family members |

### Item Endpoints
| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/api/items/` | List all items with filtering and search |
| POST | `/api/items/` | Add a new item |
| GET | `/api/items/{id}/` | Get item details |
| PUT | `/api/items/{id}/` | Update an item |
| DELETE | `/api/items/{id}/` | Remove an item |
| PATCH | `/api/items/{id}/quantity/` | Quick update quantity |

### Category Endpoints
| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/api/categories/` | List all categories |
| POST | `/api/categories/` | Create custom category |
| PUT | `/api/categories/{id}/` | Update a category |
| DELETE | `/api/categories/{id}/` | Delete a custom category |

### Location Endpoints
| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/api/locations/` | List all locations |
| POST | `/api/locations/` | Create custom location |
| PUT | `/api/locations/{id}/` | Update a location |
| DELETE | `/api/locations/{id}/` | Delete a custom location |

### Shop Endpoints
| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/api/shops/` | List all shops |
| POST | `/api/shops/` | Create custom shop |
| PUT | `/api/shops/{id}/` | Update a shop |
| DELETE | `/api/shops/{id}/` | Delete a custom shop |

### Report Endpoints
| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/api/reports/summary/` | Total items, value, etc. |
| GET | `/api/reports/by-location/` | Items grouped by location |
| GET | `/api/reports/by-category/` | Items grouped by category |
| GET | `/api/reports/by-shop/` | Items grouped by shop |
| GET | `/api/reports/by-purchase-date/` | Items grouped by purchase date |

### CSV Import/Export Endpoints
| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/api/export/csv/` | Export all items to CSV |
| POST | `/api/import/csv/` | Import items from CSV file |

### Query Parameters for Item Listing
- `?search=` — Search by item name
- `?category=` — Filter by category ID
- `?location=` — Filter by location ID
- `?shop=` — Filter by shop ID
- `?purchase_date_from=` — Filter from date
- `?purchase_date_to=` — Filter to date
- `?is_necessity=` — Filter necessity items
- `?ordering=` — Sort by field (name, quantity, purchase_date, created_at)
- `?page=` — Pagination

---

## 5. Flutter App Structure

### Screen Flow

```mermaid
graph TD
    A[Splash Screen] --> B{Authenticated?}
    B -->|No| C[Login Screen]
    B -->|Yes| D[Home Dashboard]
    C --> E[Register Screen]
    C --> D
    E --> D

    D --> F[Items List Screen]
    D --> G[Reports Screen]
    D --> H[Settings Screen]

    F --> I[Item Detail Screen]
    F --> J[Add/Edit Item Screen]
    F --> K[Search/Filter Screen]

    G --> L[Summary Report]
    G --> M[By Location Report]
    G --> N[By Category Report]
    G --> O[By Shop Report]
    G --> P[By Date Report]

    H --> Q[Manage Categories]
    H --> R[Manage Locations]
    H --> S[Manage Shops]
    H --> T[Family Management]
    H --> U[CSV Import/Export]
    H --> V[Profile Settings]
```

### Screen Descriptions

| Screen | Description |
|--------|-------------|
| **Splash** | App logo and loading |
| **Login** | Email/password login |
| **Register** | Create account + create/join family |
| **Home Dashboard** | Overview cards showing total items, recent items, low stock alerts, quick actions |
| **Items List** | Scrollable list/grid of items with search bar and filters |
| **Item Detail** | Full details of a single item |
| **Add/Edit Item** | Form to add or edit an item |
| **Search/Filter** | Advanced search and filter panel |
| **Reports** | Various report views with charts |
| **Settings** | Manage categories, locations, shops, family, profile |
| **CSV Import/Export** | Upload CSV or download current data |

### Flutter Project Structure

```
inventory_app/
├── lib/
│   ├── main.dart
│   ├── app.dart
│   ├── config/
│   │   ├── api_config.dart
│   │   ├── theme.dart
│   │   └── routes.dart
│   ├── models/
│   │   ├── user.dart
│   │   ├── family.dart
│   │   ├── item.dart
│   │   ├── category.dart
│   │   ├── location.dart
│   │   └── shop.dart
│   ├── providers/
│   │   ├── auth_provider.dart
│   │   ├── item_provider.dart
│   │   ├── category_provider.dart
│   │   ├── location_provider.dart
│   │   ├── shop_provider.dart
│   │   └── report_provider.dart
│   ├── services/
│   │   ├── api_service.dart
│   │   ├── auth_service.dart
│   │   ├── item_service.dart
│   │   ├── csv_service.dart
│   │   └── report_service.dart
│   ├── screens/
│   │   ├── splash/
│   │   ├── auth/
│   │   │   ├── login_screen.dart
│   │   │   └── register_screen.dart
│   │   ├── home/
│   │   │   └── dashboard_screen.dart
│   │   ├── items/
│   │   │   ├── items_list_screen.dart
│   │   │   ├── item_detail_screen.dart
│   │   │   └── add_edit_item_screen.dart
│   │   ├── reports/
│   │   │   ├── reports_screen.dart
│   │   │   └── report_detail_screen.dart
│   │   └── settings/
│   │       ├── settings_screen.dart
│   │       ├── manage_categories_screen.dart
│   │       ├── manage_locations_screen.dart
│   │       ├── manage_shops_screen.dart
│   │       └── family_management_screen.dart
│   └── widgets/
│       ├── item_card.dart
│       ├── search_bar.dart
│       ├── filter_panel.dart
│       ├── report_chart.dart
│       └── common/
│           ├── loading_indicator.dart
│           └── error_widget.dart
├── test/
├── pubspec.yaml
└── README.md
```

### Key Flutter Packages
| Package | Purpose |
|---------|---------|
| `provider` or `riverpod` | State management |
| `dio` | HTTP client for API calls |
| `go_router` | Navigation and routing |
| `fl_chart` | Charts for reports |
| `csv` | CSV parsing on client side |
| `file_picker` | File selection for CSV import |
| `shared_preferences` | Local token storage |
| `intl` | Date formatting |

---

## 6. Django Backend Structure

```
inventory_backend/
├── manage.py
├── requirements.txt
├── .env
├── config/
│   ├── __init__.py
│   ├── settings.py
│   ├── urls.py
│   ├── wsgi.py
│   └── asgi.py
├── apps/
│   ├── accounts/
│   │   ├── models.py          # User model extension
│   │   ├── serializers.py
│   │   ├── views.py
│   │   ├── urls.py
│   │   └── tests.py
│   ├── families/
│   │   ├── models.py          # Family model
│   │   ├── serializers.py
│   │   ├── views.py
│   │   ├── urls.py
│   │   └── tests.py
│   ├── inventory/
│   │   ├── models.py          # Item, Category, Location, Shop
│   │   ├── serializers.py
│   │   ├── views.py
│   │   ├── urls.py
│   │   ├── filters.py         # Django-filter for search/filter
│   │   ├── management/
│   │   │   └── commands/
│   │   │       └── seed_defaults.py  # Seed default categories/locations/shops
│   │   └── tests.py
│   ├── reports/
│   │   ├── views.py
│   │   ├── urls.py
│   │   └── services.py        # Report generation logic
│   └── csv_handler/
│       ├── views.py
│       ├── urls.py
│       └── services.py        # CSV import/export logic
└── utils/
    ├── permissions.py          # Family-scoped permissions
    └── pagination.py           # Custom pagination
```

### Key Django Packages
| Package | Purpose |
|---------|---------|
| `djangorestframework` | REST API framework |
| `djangorestframework-simplejwt` | JWT authentication |
| `django-filter` | Filtering querysets |
| `django-cors-headers` | CORS for Flutter web |
| `psycopg2-binary` | PostgreSQL adapter |
| `python-decouple` | Environment variables |
| `drf-spectacular` | API documentation (Swagger) |

---

## 7. CSV Format

### Export/Import CSV columns:
```
name,local_name,description,quantity,price,purchase_date,is_necessity,category,location,shop,notes
"Paper Towels","","Kitchen roll",6,3.50,2026-01-15,true,"Cleaning Supplies","Kitchen","Tesco","Buy in bulk"
"Hoisin Sauce","海鲜酱","Chinese BBQ sauce used for stir fry",2,2.99,2026-02-01,false,"Food & Groceries","Kitchen","Wing Yip","Check expiry date"
```

### Field Descriptions
| Field | Required | Description |
|-------|----------|-------------|
| `name` | Yes | Item name in English |
| `local_name` | No | Item name in its original language - useful for foreign/imported products |
| `description` | No | Detailed description of the item: what it is, what it is used for |
| `quantity` | Yes | Number of units |
| `price` | No | Price per unit |
| `purchase_date` | No | Date of purchase in YYYY-MM-DD format |
| `is_necessity` | No | Whether this is a necessity item: true or false |
| `category` | No | Category name |
| `location` | No | Storage location name |
| `shop` | No | Shop name where purchased |
| `notes` | No | Additional notes |

---

## 8. Feature Priorities

### Phase 1 - Core (MVP)
- User authentication (register, login, logout)
- Family creation and joining
- CRUD operations for items
- Categories, locations, and shops management
- Default seed data for categories, locations, and shops
- Basic item listing with search

### Phase 2 - Enhanced
- Advanced filtering and sorting
- Reports with charts
- CSV export
- CSV import
- Quick quantity update

### Phase 3 - Polish
- Dashboard with summary cards and recent activity
- Low stock alerts/notifications
- Item images/photos
- Dark mode theme
- Responsive web design optimizations

---

## 9. Security Considerations
- All API endpoints require authentication (except register/login)
- Items are scoped to the user's family - users can only see their family's items
- Family invite codes should be unique and optionally expiring
- Input validation on both frontend and backend
- Rate limiting on authentication endpoints
- HTTPS in production

---

## 10. Deployment Considerations
- **Backend**: Docker container deployed to a VPS or cloud service
- **Database**: Managed PostgreSQL (or self-hosted in Docker)
- **Flutter Web**: Built and served as static files via Nginx
- **Flutter Mobile**: Built and distributed via app stores or direct APK
