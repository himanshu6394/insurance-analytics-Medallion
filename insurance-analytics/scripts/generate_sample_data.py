import json
import random
import sys
import os
from datetime import datetime, timedelta
from faker import Faker

# Add parent directory to sys.path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from utils.logger import setup_logger

class SampleDataGenerator:
    """Generate realistic sample insurance data"""
    
    def __init__(self, seed: int = 42):
        self.fake = Faker()
        Faker.seed(seed)
        random.seed(seed)
        self.logger = setup_logger(__name__)
        
        # Insurance-specific data
        self.policy_types = ['Auto', 'Home', 'Life', 'Health', 'Travel', 'Business']
        self.claim_types = ['Accident', 'Theft', 'Fire', 'Flood', 'Medical', 'Vandalism']
        self.states = ['CA', 'TX', 'NY', 'FL', 'IL', 'PA', 'OH', 'GA', 'NC', 'MI']
        self.risk_levels = ['Low', 'Medium', 'High']
        
    def generate_customers(self, count: int = 5000) -> list:
        """Generate customer data"""
        self.logger.info(f"Generating {count} customer records...")
        
        customers = []
        for i in range(count):
            customer = {
                'customer_id': f'CUST_{i+1:06d}',
                'first_name': self.fake.first_name(),
                'last_name': self.fake.last_name(),
                'email': self.fake.email(),
                'phone': self.fake.phone_number(),
                'date_of_birth': self.fake.date_of_birth(minimum_age=18, maximum_age=80).isoformat(),
                'gender': random.choice(['M', 'F']),
                'address': self.fake.street_address(),
                'city': self.fake.city(),
                'state': random.choice(self.states),
                'zip_code': self.fake.zipcode(),
                'registration_date': self.fake.date_between(start_date='-5y', end_date='today').isoformat(),
                'risk_score': round(random.uniform(0.1, 1.0), 2),
                'income_level': random.choice(['Low', 'Medium', 'High', 'Premium']),
                'marital_status': random.choice(['Single', 'Married', 'Divorced', 'Widowed'])
            }
            customers.append(customer)
        
        return customers
    
    def generate_policies(self, customers: list, count: int = 5000) -> list:
        """Generate policy data"""
        self.logger.info(f"Generating {count} policy records...")
        
        policies = []
        customer_ids = [c['customer_id'] for c in customers]
        
        for i in range(count):
            start_date = self.fake.date_between(start_date='-3y', end_date='today')
            end_date = start_date + timedelta(days=365)
            
            policy = {
                'policy_id': f'POL_{i+1:06d}',
                'customer_id': random.choice(customer_ids),
                'policy_type': random.choice(self.policy_types),
                'coverage_amount': round(random.uniform(10000, 500000), 2),
                'premium_amount': round(random.uniform(500, 5000), 2),
                'deductible': round(random.uniform(250, 2500), 2),
                'start_date': start_date.isoformat(),
                'end_date': end_date.isoformat(),
                'status': random.choice(['Active', 'Expired', 'Cancelled', 'Pending']),
                'agent_id': f'AGENT_{random.randint(1, 100):03d}',
                'risk_level': random.choice(self.risk_levels),
                'payment_frequency': random.choice(['Monthly', 'Quarterly', 'Semi-Annual', 'Annual'])
            }
            policies.append(policy)
        
        return policies
    
    def generate_claims(self, policies: list, count: int = 5000) -> list:
        """Generate claims data"""
        self.logger.info(f"Generating {count} claims records...")
        
        claims = []
        policy_ids = [p['policy_id'] for p in policies if p['status'] == 'Active']
        
        # Ensure we have enough active policies
        if len(policy_ids) < count:
            policy_ids = [p['policy_id'] for p in policies] * (count // len(policies) + 1)
        
        for i in range(count):
            claim_date = self.fake.date_between(start_date='-2y', end_date='today')
            
            claim = {
                'claim_id': f'CLM_{i+1:06d}',
                'policy_id': random.choice(policy_ids),
                'claim_date': claim_date.isoformat(),
                'claim_type': random.choice(self.claim_types),
                'claim_amount': round(random.uniform(100, 50000), 2),
                'claim_status': random.choice(['Open', 'Closed', 'Pending', 'Denied']),
                'description': self.fake.sentence(nb_words=10),
                'adjuster_id': f'ADJ_{random.randint(1, 50):03d}',
                'settlement_amount': None,
                'settlement_date': None,
                'fraud_score': round(random.uniform(0.0, 1.0), 3)
            }
            
            # Add settlement info for closed claims
            if claim['claim_status'] == 'Closed':
                claim['settlement_amount'] = round(claim['claim_amount'] * random.uniform(0.7, 1.0), 2)
                claim['settlement_date'] = (claim_date + timedelta(days=random.randint(30, 180))).isoformat()
            
            claims.append(claim)
        
        return claims
    
    def generate_payments(self, policies: list, count: int = 5000) -> list:
        """Generate payment data"""
        self.logger.info(f"Generating {count} payment records...")
        
        payments = []
        active_policies = [p for p in policies if p['status'] == 'Active']
        
        for i in range(count):
            policy = random.choice(active_policies)
            payment_date = self.fake.date_between(start_date='-2y', end_date='today')
            
            payment = {
                'payment_id': f'PAY_{i+1:06d}',
                'policy_id': policy['policy_id'],
                'payment_date': payment_date.isoformat(),
                'payment_amount': round(policy['premium_amount'] / 12, 2),  # Monthly payment
                'payment_method': random.choice(['Credit Card', 'Bank Transfer', 'Check', 'Auto Pay']),
                'payment_status': random.choice(['Successful', 'Failed', 'Pending', 'Refunded']),
                'transaction_id': f'TXN_{random.randint(100000, 999999)}',
                'payment_type': random.choice(['Premium', 'Deductible', 'Fee', 'Penalty'])
            }
            payments.append(payment)
        
        return payments
    
    def save_to_json(self, data: list, filename: str):
        """Save data to JSON file"""
        os.makedirs('data/raw', exist_ok=True)
        filepath = f'data/raw/{filename}'
        
        with open(filepath, 'w') as f:
            json.dump(data, f, indent=2, default=str)
        
        self.logger.info(f"Saved {len(data)} records to {filepath}")
    
    def generate_all_data(self):
        """Generate all sample datasets"""
        self.logger.info("Starting sample data generation...")
        
        # Generate customers first
        customers = self.generate_customers(5000)
        self.save_to_json(customers, 'customers.json')
        
        # Generate policies based on customers
        policies = self.generate_policies(customers, 5000)
        self.save_to_json(policies, 'policies.json')
        
        # Generate claims based on policies
        claims = self.generate_claims(policies, 5000)
        self.save_to_json(claims, 'claims.json')
        
        # Generate payments based on policies
        payments = self.generate_payments(policies, 5000)
        self.save_to_json(payments, 'payments.json')
        
        self.logger.info("Sample data generation completed!")
        
        # Print summary
        print(f"\nGenerated sample data:")
        print(f"- Customers: {len(customers)} records")
        print(f"- Policies: {len(policies)} records") 
        print(f"- Claims: {len(claims)} records")
        print(f"- Payments: {len(payments)} records")
        print(f"\nFiles saved to data/raw/ directory")

if __name__ == "__main__":
    generator = SampleDataGenerator()
    generator.generate_all_data()
