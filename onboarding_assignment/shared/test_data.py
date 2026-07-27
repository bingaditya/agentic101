"""Test customers for all frameworks"""

from schemas import CustomerInput

# Test Case 1: Normal customer - Low Risk
CUSTOMER_1 = CustomerInput(
    first_name="John",
    last_name="Smith",
    email="john.smith@email.com",
    phone="555-123-4567",
    street_address="123 Main St",
    city="Boston",
    state="MA",
    zip_code="02101",
    country="USA",
    account_type="checking",
    initial_deposit=5000,
    date_of_birth="1985-05-15",
    employment_status="employed"
)

# Test Case 2: Business account - Medium Risk
CUSTOMER_2 = CustomerInput(
    first_name="Sarah",
    last_name="Johnson",
    email="sarah.johnson@business.com",
    phone="555-987-6543",
    street_address="456 Business Ave",
    city="New York",
    state="NY",
    zip_code="10001",
    country="USA",
    account_type="business",
    initial_deposit=50000,
    date_of_birth=None,  # Missing KYC
    employment_status="business_owner"
)

# Test Case 3: Minimal data - Medium Risk
CUSTOMER_3 = CustomerInput(
    first_name="Michael",
    last_name="Chen",
    email="m.chen@email.com",
    phone="555-456-7890",
    street_address="789 Oak Road",
    city="San Francisco",
    state="CA",
    zip_code="94102",
    country="USA",
    account_type="savings",
    initial_deposit=1000,
    date_of_birth=None,
    employment_status=None
)

# Test Case 4: Large deposit - High Risk
CUSTOMER_4 = CustomerInput(
    first_name="David",
    last_name="Miller",
    email="d.miller@wealth.com",
    phone="555-234-5678",
    street_address="321 Luxury Lane",
    city="Los Angeles",
    state="CA",
    zip_code="90001",
    country="USA",
    account_type="checking",
    initial_deposit=250000,
    date_of_birth="1975-12-25",
    employment_status="executive"
)

# Test Case 5: International - Medium Risk
CUSTOMER_5 = CustomerInput(
    first_name="Pierre",
    last_name="Dubois",
    email="pierre.dubois@email.com",
    phone="33-1-2345-6789",
    street_address="123 Rue de Paris",
    city="Paris",
    state="Île-de-France",
    zip_code="75001",
    country="France",
    account_type="savings",
    initial_deposit=10000,
    date_of_birth="1990-06-30",
    employment_status="employed"
)

TEST_CUSTOMERS = [CUSTOMER_1, CUSTOMER_2, CUSTOMER_3, CUSTOMER_4, CUSTOMER_5]
