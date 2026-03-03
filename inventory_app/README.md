# Household Inventory - Flutter App

A Flutter application for managing household inventory items with multi-user family support.

## Features

- **Authentication**: Login and registration with JWT tokens
- **Family Management**: Create or join families via invite codes
- **Item Management**: Add, edit, delete, and search items
- **Categories, Locations, Shops**: Organize items with customizable options
- **Reports**: View summary statistics and item breakdowns
- **CSV Import/Export**: Export and import inventory data

## Tech Stack

- Flutter 3.0+
- Provider for state management
- Dio for HTTP requests
- GoRouter for navigation
- Shared Preferences for local storage

## Project Structure

```
lib/
├── main.dart              # App entry point
├── app.dart               # App configuration and routing
├── config/
│   ├── api_config.dart    # API endpoints configuration
│   └── theme.dart         # App theme configuration
├── models/
│   ├── user.dart
│   ├── family.dart
│   ├── item.dart
│   ├── category.dart
│   ├── location.dart
│   └── shop.dart
├── providers/
│   ├── auth_provider.dart
│   └── inventory_provider.dart
├── services/
│   └── api_service.dart
├── screens/
│   ├── splash/
│   ├── auth/
│   ├── home/
│   ├── items/
│   ├── reports/
│   └── settings/
└── widgets/
    └── common/
```

## Getting Started

### Prerequisites

- Flutter SDK 3.0 or higher
- Dart SDK 3.0 or higher
- A running backend server (see ../backend/README.md)

### Installation

1. Install dependencies:
```bash
flutter pub get
```

2. Configure the API endpoint:
   - Edit `lib/config/api_config.dart`
   - Update `baseUrl` to match your backend server
   - For Android emulator, use `http://10.0.2.2:8000`
   - For iOS simulator or web, use `http://localhost:8000`

3. Run the app:
```bash
# For web
flutter run -d chrome

# For mobile (with emulator/device connected)
flutter run
```

## Configuration

### API Base URL

Update the `baseUrl` in `lib/config/api_config.dart`:

```dart
static const String baseUrl = 'http://YOUR_SERVER_IP:8000';
```

### Platform-Specific Notes

#### Android
- Add internet permission to `android/app/src/main/AndroidManifest.xml`:
```xml
<uses-permission android:name="android.permission.INTERNET"/>
```

- For local development, allow cleartext traffic in `android/app/src/main/AndroidManifest.xml`:
```xml
android:usesCleartextTraffic="true"
```

#### iOS
- No additional configuration needed for development.

#### Web
- Ensure CORS is properly configured on the backend.

## Screens

### Splash Screen
- Checks authentication status
- Redirects to login or home

### Authentication
- **Login**: Username and password login
- **Register**: Create new account
- **Family Setup**: Create or join a family

### Home Dashboard
- Summary cards (total items, quantity, necessities, low stock)
- Quick actions
- Recent items list

### Items
- **Items List**: Searchable, filterable list of items
- **Item Detail**: Full item details with quick quantity update
- **Add/Edit Item**: Form to add or edit items

### Reports
- Summary statistics
- Items by category
- Items by location

### Settings
- Family info and invite code
- Manage categories, locations, shops
- CSV import/export
- Account settings

## Dependencies

| Package | Purpose |
|---------|---------|
| provider | State management |
| dio | HTTP client |
| go_router | Navigation |
| shared_preferences | Local storage |
| intl | Date formatting |
| fl_chart | Charts (planned) |
| csv | CSV handling |
| file_picker | File selection |

## Building for Production

### Android
```bash
flutter build apk --release
```

### iOS
```bash
flutter build ios --release
```

### Web
```bash
flutter build web --release
```

## License

MIT License
