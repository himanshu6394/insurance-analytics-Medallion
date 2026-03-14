import json
import random
import os
import sys
from datetime import datetime, timedelta

# Fix Windows console encoding
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
sys.stderr.reconfigure(encoding="utf-8", errors="replace")

# Add parent directory to sys.path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

class IndianInsuranceDataGenerator:
    """Generate realistic Indian insurance data with random counts"""
    
    def __init__(self):
        # Set random seed based on current time for true randomness
        random.seed(datetime.now().microsecond)
        
        # Indian states and major cities
        self.indian_states = [
            "Maharashtra", "Karnataka", "Tamil Nadu", "Gujarat", "Rajasthan",
            "Uttar Pradesh", "West Bengal", "Madhya Pradesh", "Bihar", "Odisha",
            "Andhra Pradesh", "Kerala", "Haryana", "Punjab", "Assam",
            "Telangana", "Jharkhand", "Himachal Pradesh", "Uttarakhand", "Chhattisgarh",
            "Goa", "Tripura", "Meghalaya", "Manipur", "Nagaland", "Arunachal Pradesh"
        ]
        
        self.cities = {
            "Maharashtra": ["Mumbai", "Pune", "Nagpur", "Nashik", "Aurangabad", "Solapur", "Thane"],
            "Karnataka": ["Bangalore", "Mysore", "Hubli", "Mangalore", "Belgaum", "Gulbarga"],
            "Tamil Nadu": ["Chennai", "Coimbatore", "Madurai", "Tiruchirappalli", "Salem", "Tiruppur"],
            "Gujarat": ["Ahmedabad", "Surat", "Vadodara", "Rajkot", "Bhavnagar", "Jamnagar"],
            "Rajasthan": ["Jaipur", "Jodhpur", "Udaipur", "Kota", "Ajmer", "Bikaner"],
            "Uttar Pradesh": ["Lucknow", "Kanpur", "Agra", "Varanasi", "Meerut", "Allahabad"],
            "West Bengal": ["Kolkata", "Howrah", "Durgapur", "Asansol", "Siliguri", "Malda"],
            "Delhi": ["New Delhi", "Delhi", "Gurgaon", "Noida", "Faridabad", "Ghaziabad"]
        }
        
        self.first_names_male = [
            "Aarav", "Vivaan", "Arjun", "Sai", "Vihaan", "Rajesh", "Amit", "Suresh",
            "Vikash", "Rohit", "Kiran", "Anil", "Rahul", "Vishal", "Ravi", "Ashish",
            "Nitin", "Deepak", "Sanjay", "Prakash", "Mahesh", "Ganesh", "Ramesh"
        ]
        
        self.first_names_female = [
            "Aadhya", "Ananya", "Diya", "Kavya", "Saanvi", "Priya", "Neha", "Pooja",
            "Deepika", "Shreya", "Meera", "Sunita", "Rekha", "Sita", "Geeta", "Radha",
            "Kavitha", "Lakshmi", "Sushma", "Vandana", "Usha", "Shobha"
        ]
        
        self.last_names = [
            "Sharma", "Verma", "Singh", "Kumar", "Gupta", "Agarwal", "Joshi", "Patel",
            "Shah", "Reddy", "Nair", "Iyer", "Choudhury", "Mishra", "Pandey", "Rao",
            "Chopra", "Kapoor", "Malhotra", "Sinha", "Banerjee", "Mukherjee", "Agrawal",
            "Jain", "Mehta", "Saxena", "Goel", "Tiwari", "Shukla", "Dubey", "Yadav"
        ]
        
        # Insurance specific data for India
        self.policy_types = [
            "Life Insurance", "Health Insurance", "Motor Insurance", 
            "Home Insurance", "Travel Insurance", "Term Life Insurance"
        ]
        
        self.claim_types = [
            "Medical Treatment", "Accident", "Death Benefit", "Hospitalization",
            "Surgery", "Emergency Treatment", "Vehicle Damage", "Theft",
            "Fire Damage", "Natural Disaster", "Critical Illness", "Maternity"
        ]
        
        self.occupations = [
            "Software Engineer", "Doctor", "Teacher", "Business Owner", "Government Employee",
            "Farmer", "Engineer", "Consultant", "Banker", "Lawyer", "Accountant",
            "Sales Executive", "Manager", "Clerk", "Driver", "Shopkeeper", "Student"
        ]
        
        # Generate truly random counts (different each time)
        base_time = int(datetime.now().timestamp())
        random.seed(base_time)
        
        self.customer_count = random.randint(2500, 9500)
        self.policy_count = random.randint(3000, 8500)
        self.claim_count = random.randint(800, 3500)
        self.payment_count = random.randint(4000, 9800)
        
        print(f"Generating datasets with random counts:")
        print(f"  Customers : {self.customer_count:,}")
        print(f"  Policies  : {self.policy_count:,}")
        print(f"  Claims    : {self.claim_count:,}")
        print(f"  Payments  : {self.payment_count:,}")

    def generate_customers(self) -> list:
        """Generate customer data with Indian demographics"""
        customers = []
        
        for i in range(1, self.customer_count + 1):
            # Random state selection with weighted distribution (Mumbai, Delhi, Bangalore more common)
            state_weights = {
                "Maharashtra": 0.15, "Karnataka": 0.12, "Tamil Nadu": 0.10,
                "Delhi": 0.08, "Gujarat": 0.07, "Uttar Pradesh": 0.08,
                "West Bengal": 0.06, "Rajasthan": 0.05, "Haryana": 0.04,
                "Punjab": 0.04, "Kerala": 0.04, "Andhra Pradesh": 0.05
            }
            
            # Fill remaining states with smaller weights
            remaining_states = [s for s in self.indian_states if s not in state_weights]
            remaining_weight = 1 - sum(state_weights.values())
            for state in remaining_states:
                state_weights[state] = remaining_weight / len(remaining_states)
            
            state = random.choices(self.indian_states, weights=[state_weights[s] for s in self.indian_states])[0]
            city = random.choice(self.cities.get(state, [f"{state} City"]))
            
            # Gender-based name selection
            gender = random.choices(["Male", "Female"], weights=[0.52, 0.48])[0]
            first_name = random.choice(self.first_names_male if gender == "Male" else self.first_names_female)
            
            # Age distribution realistic for insurance customers
            age = random.choices(
                range(18, 80),
                weights=[1 if 25 <= a <= 55 else 0.3 for a in range(18, 80)]
            )[0]
            
            # Income based on city tier and occupation
            if city in ["Mumbai", "Delhi", "Bangalore", "Pune", "Chennai", "Hyderabad"]:
                income_base = random.randint(400000, 2500000)  # Tier 1 cities
            elif city in ["Ahmedabad", "Surat", "Jaipur", "Lucknow", "Kanpur", "Nagpur"]:
                income_base = random.randint(250000, 1500000)  # Tier 2 cities
            else:
                income_base = random.randint(150000, 800000)   # Tier 3 cities
            
            customer = {
                "customer_id": f"CUST{i:06d}",
                "first_name": first_name,
                "last_name": random.choice(self.last_names),
                "age": age,
                "gender": gender,
                "state": state,
                "city": city,
                "pincode": f"{random.randint(100000, 999999)}",
                "phone": f"+91-{random.randint(6000000000, 9999999999)}",
                "email": f"customer{i}@email.com",
                "annual_income": income_base,
                "occupation": random.choice(self.occupations),
                "created_date": self._random_date_past().isoformat()
            }
            customers.append(customer)
        
        return customers

    def generate_policies(self) -> list:
        """Generate policy data with realistic Indian premium amounts"""
        policies = []
        
        # Weighted distribution for policy types
        policy_weights = {
            "Health Insurance": 0.35,
            "Life Insurance": 0.25,
            "Motor Insurance": 0.20,
            "Term Life Insurance": 0.12,
            "Home Insurance": 0.06,
            "Travel Insurance": 0.02
        }
        
        for i in range(1, self.policy_count + 1):
            policy_type = random.choices(
                list(policy_weights.keys()),
                weights=list(policy_weights.values())
            )[0]
            
            # Realistic premium ranges for different policy types in India
            if policy_type == "Life Insurance":
                premium = random.randint(25000, 250000)
                sum_assured = premium * random.randint(15, 30)
            elif policy_type == "Health Insurance":
                premium = random.randint(12000, 80000)
                sum_assured = random.choices(
                    [300000, 500000, 1000000, 1500000, 2000000],
                    weights=[0.3, 0.25, 0.25, 0.15, 0.05]
                )[0]
            elif policy_type == "Motor Insurance":
                premium = random.randint(8000, 45000)
                sum_assured = random.choices(
                    [500000, 800000, 1200000, 1500000, 2000000],
                    weights=[0.4, 0.25, 0.2, 0.1, 0.05]
                )[0]
            elif policy_type == "Term Life Insurance":
                premium = random.randint(8000, 50000)
                sum_assured = premium * random.randint(50, 100)
            elif policy_type == "Home Insurance":
                premium = random.randint(5000, 25000)
                sum_assured = random.randint(1000000, 5000000)
            else:  # Travel Insurance
                premium = random.randint(500, 5000)
                sum_assured = random.randint(100000, 500000)
            
            policy = {
                "policy_id": f"POL{i:06d}",
                "customer_id": f"CUST{random.randint(1, min(self.customer_count, i+100)):06d}",
                "policy_type": policy_type,
                "policy_status": random.choices(
                    ["Active", "Lapsed", "Cancelled", "Pending"],
                    weights=[0.75, 0.15, 0.08, 0.02]
                )[0],
                "premium_amount": premium,
                "sum_assured": sum_assured,
                "policy_start_date": self._random_date_past().isoformat(),
                "policy_end_date": self._random_date_future().isoformat(),
                "agent_id": f"AGT{random.randint(1, 150):03d}",
                "commission_rate": round(random.uniform(0.05, 0.18), 3)
            }
            policies.append(policy)
        
        return policies

    def generate_claims(self) -> list:
        """Generate claims data with realistic Indian amounts"""
        claims = []
        
        # Weighted distribution for claim types
        claim_weights = {
            "Medical Treatment": 0.30,
            "Hospitalization": 0.25,
            "Accident": 0.15,
            "Vehicle Damage": 0.10,
            "Surgery": 0.08,
            "Emergency Treatment": 0.05,
            "Critical Illness": 0.03,
            "Fire Damage": 0.02,
            "Death Benefit": 0.01,
            "Natural Disaster": 0.01
        }
        
        for i in range(1, self.claim_count + 1):
            claim_type = random.choices(
                list(claim_weights.keys()),
                weights=list(claim_weights.values())
            )[0]
            
            # Realistic claim amount ranges based on type
            if claim_type in ["Medical Treatment", "Emergency Treatment"]:
                claim_amount = random.randint(5000, 200000)
            elif claim_type in ["Hospitalization", "Surgery"]:
                claim_amount = random.randint(25000, 800000)
            elif claim_type == "Critical Illness":
                claim_amount = random.randint(100000, 1500000)
            elif claim_type == "Death Benefit":
                claim_amount = random.randint(500000, 5000000)
            elif claim_type in ["Vehicle Damage", "Fire Damage"]:
                claim_amount = random.randint(15000, 600000)
            elif claim_type == "Natural Disaster":
                claim_amount = random.randint(50000, 1000000)
            else:
                claim_amount = random.randint(8000, 300000)
            
            # Realistic claim status distribution
            claim_status = random.choices(
                ["Approved", "Pending", "Rejected", "Under Investigation"],
                weights=[0.65, 0.20, 0.12, 0.03]
            )[0]
            
            claim = {
                "claim_id": f"CLM{i:06d}",
                "policy_id": f"POL{random.randint(1, min(self.policy_count, 2000)):06d}",
                "claim_type": claim_type,
                "claim_amount": claim_amount,
                "claim_status": claim_status,
                "claim_date": self._random_date_past().isoformat(),
                "settlement_date": self._random_date_future().isoformat() if claim_status == "Approved" else None,
                "loss_ratio": round(random.uniform(0.2, 1.3), 3)
            }
            claims.append(claim)
        
        return claims

    def generate_payments(self) -> list:
        """Generate payment data with Indian payment methods"""
        payments = []
        
        # Indian payment method distribution
        payment_weights = {
            "UPI": 0.35,
            "Net Banking": 0.25,
            "Credit Card": 0.15,
            "Debit Card": 0.12,
            "NEFT": 0.08,
            "RTGS": 0.03,
            "Cheque": 0.02
        }
        
        for i in range(1, self.payment_count + 1):
            payment_method = random.choices(
                list(payment_weights.keys()),
                weights=list(payment_weights.values())
            )[0]
            
            # Realistic payment amounts (typically monthly/quarterly premiums)
            payment_amount = random.randint(2000, 150000)
            
            payment_status = random.choices(
                ["Completed", "Failed", "Pending"],
                weights=[0.85, 0.12, 0.03]
            )[0]
            
            payment = {
                "payment_id": f"PAY{i:06d}",
                "policy_id": f"POL{random.randint(1, min(self.policy_count, 3000)):06d}",
                "payment_amount": payment_amount,
                "payment_date": self._random_date_past().isoformat(),
                "payment_method": payment_method,
                "payment_status": payment_status,
                "transaction_fee": random.randint(0, 50) if payment_method in ["UPI", "Net Banking"] else random.randint(10, 150)
            }
            payments.append(payment)
        
        return payments

    def _random_date_past(self) -> datetime:
        """Generate random date within last 3 years"""
        start_date = datetime.now() - timedelta(days=1095)  # 3 years
        random_days = random.randint(0, 1095)
        return start_date + timedelta(days=random_days)

    def _random_date_future(self) -> datetime:
        """Generate random future date within next 2 years"""
        start_date = datetime.now()
        random_days = random.randint(1, 730)  # 2 years
        return start_date + timedelta(days=random_days)

def main():
    """Generate all sample datasets"""
    print("Indian Insurance Sample Data Generator")
    print("=" * 50)
    
    # Create output directory
    base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    output_dir = os.path.join(base_dir, "data", "raw")
    os.makedirs(output_dir, exist_ok=True)
    
    # Initialize generator
    generator = IndianInsuranceDataGenerator()
    
    # Generate datasets
    print("\nGenerating datasets...")
    datasets = {
        "customers.json": generator.generate_customers(),
        "policies.json": generator.generate_policies(),
        "claims.json": generator.generate_claims(),
        "payments.json": generator.generate_payments()
    }
    
    # Save datasets
    print("\nSaving datasets...")
    for filename, data in datasets.items():
        filepath = os.path.join(output_dir, filename)
        with open(filepath, 'w', encoding='utf-8') as f:
            json.dump(data, f, indent=2, ensure_ascii=False)
        print(f"  [OK] {filename}: {len(data):,} records")
    
    total_records = sum(len(data) for data in datasets.values())
    print(f"\nData generation completed!")
    print(f"  Total records : {total_records:,}")
    print(f"  Output path   : {output_dir}")
    
    # State distribution sample
    customers = datasets["customers.json"]
    policies = datasets["policies.json"]
    
    state_dist = {}
    for customer in customers[:100]:
        state = customer["state"]
        state_dist[state] = state_dist.get(state, 0) + 1
    top_states = sorted(state_dist.items(), key=lambda x: x[1], reverse=True)[:5]
    print(f"  Top 5 states  : {top_states}")
    
    policy_dist = {}
    for policy in policies[:100]:
        ptype = policy["policy_type"]
        policy_dist[ptype] = policy_dist.get(ptype, 0) + 1
    print(f"  Policy types  : {sorted(policy_dist.items(), key=lambda x: x[1], reverse=True)}")

if __name__ == "__main__":
    main()
