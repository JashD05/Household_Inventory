from django.test import TestCase
from django.urls import reverse
from rest_framework.test import APITestCase, APIClient
from rest_framework import status
from apps.accounts.models import User
from apps.families.models import Family
from apps.inventory.models import Item, Category, Location, Shop


class UserModelTest(TestCase):
    """Tests for the User model."""
    
    def setUp(self):
        self.user_data = {
            'username': 'testuser',
            'email': 'test@example.com',
            'password': 'testpass123',
            'first_name': 'Test',
            'last_name': 'User',
        }
    
    def test_create_user(self):
        """Test creating a regular user."""
        user = User.objects.create_user(**self.user_data)
        self.assertEqual(user.username, 'testuser')
        self.assertEqual(user.email, 'test@example.com')
        self.assertEqual(user.role, 'member')
        self.assertFalse(user.is_family_admin)
    
    def test_user_str(self):
        """Test the string representation of a user."""
        user = User.objects.create_user(**self.user_data)
        self.assertEqual(str(user), 'testuser')


class FamilyModelTest(TestCase):
    """Tests for the Family model."""
    
    def test_create_family(self):
        """Test creating a family with auto-generated invite code."""
        family = Family.objects.create(name='Test Family')
        self.assertEqual(family.name, 'Test Family')
        self.assertIsNotNone(family.invite_code)
        self.assertEqual(len(family.invite_code), 8)
    
    def test_family_str(self):
        """Test the string representation of a family."""
        family = Family.objects.create(name='Test Family')
        self.assertEqual(str(family), 'Test Family')


class CategoryModelTest(TestCase):
    """Tests for the Category model."""
    
    def test_create_category(self):
        """Test creating a category."""
        category = Category.objects.create(name='Food & Groceries', icon='🍎')
        self.assertEqual(category.name, 'Food & Groceries')
        self.assertEqual(category.icon, '🍎')
        self.assertFalse(category.is_default)
    
    def test_category_str(self):
        """Test the string representation of a category."""
        category = Category.objects.create(name='Food & Groceries')
        self.assertEqual(str(category), 'Food & Groceries')


class ItemModelTest(TestCase):
    """Tests for the Item model."""
    
    def setUp(self):
        self.family = Family.objects.create(name='Test Family')
        self.user = User.objects.create_user(
            username='testuser',
            password='testpass123'
        )
        self.user.family = self.family
        self.user.save()
        
        self.category = Category.objects.create(name='Food')
        self.location = Location.objects.create(name='Kitchen')
        self.shop = Shop.objects.create(name='Tesco')
    
    def test_create_item(self):
        """Test creating an item."""
        item = Item.objects.create(
            name='Milk',
            local_name='牛奶',
            description='2% semi-skimmed milk',
            quantity=2,
            price=1.50,
            is_necessity=True,
            category=self.category,
            location=self.location,
            shop=self.shop,
            family=self.family,
            added_by=self.user
        )
        self.assertEqual(item.name, 'Milk')
        self.assertEqual(item.local_name, '牛奶')
        self.assertEqual(item.quantity, 2)
        self.assertTrue(item.is_necessity)
    
    def test_item_total_value(self):
        """Test calculating total value of an item."""
        item = Item.objects.create(
            name='Milk',
            quantity=3,
            price=2.00,
            family=self.family,
            added_by=self.user
        )
        self.assertEqual(item.total_value, 6.00)


class AuthAPITest(APITestCase):
    """Tests for authentication API endpoints."""
    
    def setUp(self):
        self.client = APIClient()
        self.register_url = reverse('register')
        self.login_url = reverse('login')
        self.me_url = reverse('user_profile')
        
        self.user_data = {
            'username': 'testuser',
            'email': 'test@example.com',
            'password': 'testpass123',
            'password2': 'testpass123',
        }
    
    def test_user_registration(self):
        """Test user registration."""
        response = self.client.post(self.register_url, self.user_data)
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(response.data['username'], 'testuser')
    
    def test_user_registration_password_mismatch(self):
        """Test registration with mismatched passwords."""
        data = self.user_data.copy()
        data['password2'] = 'wrongpass'
        response = self.client.post(self.register_url, data)
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
    
    def test_user_login(self):
        """Test user login."""
        # First register a user
        self.client.post(self.register_url, self.user_data)
        
        # Then login
        login_data = {
            'username': 'testuser',
            'password': 'testpass123'
        }
        response = self.client.post(self.login_url, login_data)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertIn('access', response.data)
        self.assertIn('refresh', response.data)
    
    def test_user_login_invalid_credentials(self):
        """Test login with invalid credentials."""
        login_data = {
            'username': 'nonexistent',
            'password': 'wrongpass'
        }
        response = self.client.post(self.login_url, login_data)
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)
    
    def test_get_profile_authenticated(self):
        """Test getting user profile when authenticated."""
        # Register and login
        self.client.post(self.register_url, self.user_data)
        login_data = {
            'username': 'testuser',
            'password': 'testpass123'
        }
        response = self.client.post(self.login_url, login_data)
        token = response.data['access']
        
        # Get profile
        self.client.credentials(HTTP_AUTHORIZATION=f'Bearer {token}')
        response = self.client.get(self.me_url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['username'], 'testuser')


class FamilyAPITest(APITestCase):
    """Tests for family API endpoints."""
    
    def setUp(self):
        self.client = APIClient()
        
        # Create a user
        self.user = User.objects.create_user(
            username='testuser',
            password='testpass123'
        )
        
        # Login and get token
        login_data = {
            'username': 'testuser',
            'password': 'testpass123'
        }
        response = self.client.post(reverse('login'), login_data)
        self.token = response.data['access']
        self.client.credentials(HTTP_AUTHORIZATION=f'Bearer {self.token}')
    
    def test_create_family(self):
        """Test creating a family."""
        data = {'name': 'Test Family'}
        response = self.client.post(reverse('family_create'), data)
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(response.data['name'], 'Test Family')
    
    def test_join_family(self):
        """Test joining a family."""
        # Create a family
        family = Family.objects.create(name='Existing Family')
        invite_code = family.invite_code
        
        # Join the family
        response = self.client.post(
            reverse('family_join'),
            {'invite_code': invite_code}
        )
        self.assertEqual(response.status_code, status.HTTP_200_OK)


class ItemAPITest(APITestCase):
    """Tests for item API endpoints."""
    
    def setUp(self):
        self.client = APIClient()
        
        # Create family and user
        self.family = Family.objects.create(name='Test Family')
        self.user = User.objects.create_user(
            username='testuser',
            password='testpass123'
        )
        self.user.family = self.family
        self.user.save()
        
        # Create category, location, shop
        self.category = Category.objects.create(name='Food')
        self.location = Location.objects.create(name='Kitchen')
        self.shop = Shop.objects.create(name='Tesco')
        
        # Login and get token
        login_data = {
            'username': 'testuser',
            'password': 'testpass123'
        }
        response = self.client.post(reverse('login'), login_data)
        self.token = response.data['access']
        self.client.credentials(HTTP_AUTHORIZATION=f'Bearer {self.token}')
    
    def test_create_item(self):
        """Test creating an item."""
        data = {
            'name': 'Milk',
            'local_name': '牛奶',
            'description': '2% milk',
            'quantity': 2,
            'price': 1.50,
            'is_necessity': True,
            'category': self.category.id,
            'location': self.location.id,
            'shop': self.shop.id,
        }
        response = self.client.post(reverse('item_list_create'), data)
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(response.data['name'], 'Milk')
    
    def test_list_items(self):
        """Test listing items."""
        # Create some items
        Item.objects.create(
            name='Item 1',
            quantity=1,
            family=self.family,
            added_by=self.user
        )
        Item.objects.create(
            name='Item 2',
            quantity=2,
            family=self.family,
            added_by=self.user
        )
        
        response = self.client.get(reverse('item_list_create'))
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertGreaterEqual(len(response.data), 2)
    
    def test_update_item(self):
        """Test updating an item."""
        item = Item.objects.create(
            name='Original Name',
            quantity=1,
            family=self.family,
            added_by=self.user
        )
        
        data = {'name': 'Updated Name', 'quantity': 5}
        response = self.client.put(
            reverse('item_detail', kwargs={'pk': item.id}),
            data
        )
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['name'], 'Updated Name')
    
    def test_delete_item(self):
        """Test deleting an item."""
        item = Item.objects.create(
            name='To Delete',
            quantity=1,
            family=self.family,
            added_by=self.user
        )
        
        response = self.client.delete(
            reverse('item_detail', kwargs={'pk': item.id})
        )
        self.assertEqual(response.status_code, status.HTTP_204_NO_CONTENT)
        self.assertFalse(Item.objects.filter(id=item.id).exists())
    
    def test_search_items(self):
        """Test searching items."""
        Item.objects.create(
            name='Apple Juice',
            quantity=1,
            family=self.family,
            added_by=self.user
        )
        Item.objects.create(
            name='Orange Juice',
            quantity=1,
            family=self.family,
            added_by=self.user
        )
        Item.objects.create(
            name='Bread',
            quantity=1,
            family=self.family,
            added_by=self.user
        )
        
        response = self.client.get(
            reverse('item_list_create'),
            {'search': 'Juice'}
        )
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        # Should return Apple Juice and Orange Juice (paginated response)
        self.assertIn('results', response.data)
        self.assertEqual(len(response.data['results']), 2)
