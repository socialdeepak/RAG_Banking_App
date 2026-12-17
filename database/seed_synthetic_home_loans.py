import json

from database.db_connection import DatabaseConnection


SYNTHETIC_VEHICLE_LOANS = [
    {"customer_id": "VL-SYN-001", "name": "Aditya Rao", "phone": "+91-9100000001", "email": "aditya.rao@example.com", "loan_account": "VLACC-200001", "vehicle_make": "Toyota", "vehicle_model": "Hyryder", "loan_amount": 1800000, "outstanding_principal": 1250000, "interest_rate": 9.25, "tenure_months": 60, "remaining_tenure_months": 38, "emi": 37500, "loan_status": "Active", "payment_status": "Regular", "next_emi_date": "2026-12-08", "relationship_manager": "Riya Nair"},
    {"customer_id": "VL-SYN-002", "name": "Fatima Khan", "phone": "+91-9100000002", "email": "fatima.khan@example.com", "loan_account": "VLACC-200002", "vehicle_make": "Hyundai", "vehicle_model": "Creta", "loan_amount": 1500000, "outstanding_principal": 980000, "interest_rate": 9.10, "tenure_months": 60, "remaining_tenure_months": 30, "emi": 31200, "loan_status": "Active", "payment_status": "Regular", "next_emi_date": "2026-12-12", "relationship_manager": "Vikram Rao"},
    {"customer_id": "VL-SYN-003", "name": "Naveen Kumar", "phone": "+91-9100000003", "email": "naveen.kumar@example.com", "loan_account": "VLACC-200003", "vehicle_make": "Maruti Suzuki", "vehicle_model": "Grand Vitara", "loan_amount": 1650000, "outstanding_principal": 1420000, "interest_rate": 9.40, "tenure_months": 72, "remaining_tenure_months": 58, "emi": 28600, "loan_status": "Active", "payment_status": "Overdue", "next_emi_date": "2026-11-15", "relationship_manager": "Anita Desai"},
    {"customer_id": "VL-SYN-004", "name": "Shruti Menon", "phone": "+91-9100000004", "email": "shruti.menon@example.com", "loan_account": "VLACC-200004", "vehicle_make": "Tata", "vehicle_model": "Nexon EV", "loan_amount": 2100000, "outstanding_principal": 1650000, "interest_rate": 8.95, "tenure_months": 84, "remaining_tenure_months": 68, "emi": 33500, "loan_status": "Active", "payment_status": "Regular", "next_emi_date": "2026-12-18", "relationship_manager": "Neha Menon"},
    {"customer_id": "VL-SYN-005", "name": "Sanjay Das", "phone": "+91-9100000005", "email": "sanjay.das@example.com", "loan_account": "VLACC-200005", "vehicle_make": "Mahindra", "vehicle_model": "Thar", "loan_amount": 1950000, "outstanding_principal": 1770000, "interest_rate": 9.55, "tenure_months": 84, "remaining_tenure_months": 75, "emi": 31000, "loan_status": "Active", "payment_status": "Regular", "next_emi_date": "2026-12-20", "relationship_manager": "Debika Roy"},
]

SYNTHETIC_EDUCATION_LOANS = [
    {"customer_id": "EL-SYN-001", "name": "Ishita Malhotra", "phone": "+91-9200000001", "email": "ishita.malhotra@example.com", "loan_account": "ELACC-300001", "course": "Master of Science in Data Science", "institution": "University College London", "country": "United Kingdom", "loan_amount": 3200000, "outstanding_principal": 2750000, "interest_rate": 9.75, "tenure_months": 120, "remaining_tenure_months": 108, "emi": 0, "repayment_status": "Moratorium", "course_status": "In progress", "next_emi_date": "2027-06-30", "relationship_manager": "Simran Gill"},
    {"customer_id": "EL-SYN-002", "name": "Kabir Joshi", "phone": "+91-9200000002", "email": "kabir.joshi@example.com", "loan_account": "ELACC-300002", "course": "MBA", "institution": "IIM Ahmedabad", "country": "India", "loan_amount": 2400000, "outstanding_principal": 2100000, "interest_rate": 9.50, "tenure_months": 96, "remaining_tenure_months": 82, "emi": 0, "repayment_status": "Moratorium", "course_status": "In progress", "next_emi_date": "2027-03-31", "relationship_manager": "Karan Shah"},
    {"customer_id": "EL-SYN-003", "name": "Megha Nair", "phone": "+91-9200000003", "email": "megha.nair@example.com", "loan_account": "ELACC-300003", "course": "Bachelor of Engineering", "institution": "NIT Karnataka", "country": "India", "loan_amount": 1200000, "outstanding_principal": 850000, "interest_rate": 9.25, "tenure_months": 84, "remaining_tenure_months": 54, "emi": 18500, "repayment_status": "Repaying", "course_status": "Completed", "next_emi_date": "2026-12-10", "relationship_manager": "Neha Menon"},
    {"customer_id": "EL-SYN-004", "name": "Varun Kapoor", "phone": "+91-9200000004", "email": "varun.kapoor@example.com", "loan_account": "ELACC-300004", "course": "MS in Computer Science", "institution": "Georgia Institute of Technology", "country": "United States", "loan_amount": 4500000, "outstanding_principal": 3900000, "interest_rate": 10.10, "tenure_months": 144, "remaining_tenure_months": 132, "emi": 0, "repayment_status": "Moratorium", "course_status": "In progress", "next_emi_date": "2027-08-31", "relationship_manager": "Sai Teja"},
    {"customer_id": "EL-SYN-005", "name": "Lakshmi Iyer", "phone": "+91-9200000005", "email": "lakshmi.iyer@example.com", "loan_account": "ELACC-300005", "course": "Doctor of Medicine", "institution": "Manipal Academy of Higher Education", "country": "India", "loan_amount": 2800000, "outstanding_principal": 2200000, "interest_rate": 9.60, "tenure_months": 120, "remaining_tenure_months": 96, "emi": 26000, "repayment_status": "Repaying", "course_status": "Completed", "next_emi_date": "2026-12-25", "relationship_manager": "Arjun Mishra"},
]

SYNTHETIC_PERSONAL_LOANS = [
    {"customer_id": "PL-SYN-001", "name": "Asha Kulkarni", "loan_account": "PLACC-400001", "loan_amount": 450000, "outstanding_principal": 312000, "interest_rate": 13.5, "tenure_months": 48, "remaining_tenure_months": 31, "emi": 12180, "employment_type": "Salaried", "loan_status": "Active", "payment_status": "Regular", "relationship_manager": "Riya Nair"},
    {"customer_id": "PL-SYN-002", "name": "Imran Sheikh", "loan_account": "PLACC-400002", "loan_amount": 600000, "outstanding_principal": 498000, "interest_rate": 14.0, "tenure_months": 60, "remaining_tenure_months": 52, "emi": 13970, "employment_type": "Salaried", "loan_status": "Active", "payment_status": "Regular", "relationship_manager": "Vikram Rao"},
    {"customer_id": "PL-SYN-003", "name": "Tara Fernandes", "loan_account": "PLACC-400003", "loan_amount": 300000, "outstanding_principal": 112000, "interest_rate": 12.75, "tenure_months": 36, "remaining_tenure_months": 14, "emi": 10120, "employment_type": "Self-employed", "loan_status": "Active", "payment_status": "Regular", "relationship_manager": "Anita Desai"},
    {"customer_id": "PL-SYN-004", "name": "Dev Malhotra", "loan_account": "PLACC-400004", "loan_amount": 750000, "outstanding_principal": 681000, "interest_rate": 14.25, "tenure_months": 60, "remaining_tenure_months": 58, "emi": 17540, "employment_type": "Salaried", "loan_status": "Active", "payment_status": "Overdue", "relationship_manager": "Karan Shah"},
    {"customer_id": "PL-SYN-005", "name": "Leena Thomas", "loan_account": "PLACC-400005", "loan_amount": 500000, "outstanding_principal": 258000, "interest_rate": 13.25, "tenure_months": 48, "remaining_tenure_months": 24, "emi": 13460, "employment_type": "Salaried", "loan_status": "Active", "payment_status": "Regular", "relationship_manager": "Neha Menon"},
]

SYNTHETIC_SMALL_BUSINESS_LOANS = [
    {"customer_id": "SB-SYN-001", "name": "Blue Cedar Foods (synthetic)", "loan_account": "SBACC-500001", "business_type": "Food distribution", "facility_type": "Working capital", "facility_amount": 4200000, "outstanding_principal": 2780000, "interest_rate": 12.25, "tenure_months": 36, "loan_status": "Active", "payment_status": "Regular", "relationship_manager": "Sai Teja"},
    {"customer_id": "SB-SYN-002", "name": "Maple Bridge Tools (synthetic)", "loan_account": "SBACC-500002", "business_type": "Light manufacturing", "facility_type": "Equipment finance", "facility_amount": 6800000, "outstanding_principal": 5410000, "interest_rate": 11.75, "tenure_months": 60, "loan_status": "Active", "payment_status": "Regular", "relationship_manager": "Simran Gill"},
    {"customer_id": "SB-SYN-003", "name": "Harborline Studio (synthetic)", "loan_account": "SBACC-500003", "business_type": "Design services", "facility_type": "Term loan", "facility_amount": 2500000, "outstanding_principal": 1730000, "interest_rate": 12.5, "tenure_months": 48, "loan_status": "Active", "payment_status": "Review required", "relationship_manager": "Debika Roy"},
    {"customer_id": "SB-SYN-004", "name": "Juniper Field Supply (synthetic)", "loan_account": "SBACC-500004", "business_type": "Agricultural supplies", "facility_type": "Working capital", "facility_amount": 3500000, "outstanding_principal": 2940000, "interest_rate": 12.0, "tenure_months": 36, "loan_status": "Active", "payment_status": "Regular", "relationship_manager": "Manish Jain"},
    {"customer_id": "SB-SYN-005", "name": "North Loop Mobility (synthetic)", "loan_account": "SBACC-500005", "business_type": "Local transport", "facility_type": "Vehicle fleet finance", "facility_amount": 5100000, "outstanding_principal": 3980000, "interest_rate": 11.9, "tenure_months": 60, "loan_status": "Active", "payment_status": "Regular", "relationship_manager": "Arjun Mishra"},
]

SYNTHETIC_HOME_LOANS = [
    {"customer_id": "HL-SYN-001", "name": "Aarav Sharma", "phone": "+91-9000000001", "email": "aarav.sharma@example.com", "property_location": "Bengaluru, Karnataka", "property_type": "Apartment", "loan_account": "HLACC-100001", "loan_amount": 6500000, "outstanding_principal": 5200000, "interest_rate": 8.35, "tenure_months": 240, "remaining_tenure_months": 168, "emi": 55500, "rate_type": "Fixed for 3 years", "loan_status": "Active", "payment_status": "Regular", "next_emi_date": "2026-12-05", "relationship_manager": "Riya Nair"},
    {"customer_id": "HL-SYN-002", "name": "Meera Iyer", "phone": "+91-9000000002", "email": "meera.iyer@example.com", "property_location": "Chennai, Tamil Nadu", "property_type": "Villa", "loan_account": "HLACC-100002", "loan_amount": 9200000, "outstanding_principal": 7100000, "interest_rate": 8.50, "tenure_months": 240, "remaining_tenure_months": 132, "emi": 77200, "rate_type": "Floating", "loan_status": "Active", "payment_status": "Regular", "next_emi_date": "2026-12-10", "relationship_manager": "Vikram Rao"},
    {"customer_id": "HL-SYN-003", "name": "Rahul Verma", "phone": "+91-9000000003", "email": "rahul.verma@example.com", "property_location": "Pune, Maharashtra", "property_type": "Apartment", "loan_account": "HLACC-100003", "loan_amount": 4800000, "outstanding_principal": 4100000, "interest_rate": 8.75, "tenure_months": 180, "remaining_tenure_months": 150, "emi": 47200, "rate_type": "Floating", "loan_status": "Active", "payment_status": "Regular", "next_emi_date": "2026-12-08", "relationship_manager": "Anita Desai"},
    {"customer_id": "HL-SYN-004", "name": "Sneha Patel", "phone": "+91-9000000004", "email": "sneha.patel@example.com", "property_location": "Ahmedabad, Gujarat", "property_type": "Row house", "loan_account": "HLACC-100004", "loan_amount": 5700000, "outstanding_principal": 4500000, "interest_rate": 8.25, "tenure_months": 240, "remaining_tenure_months": 195, "emi": 48800, "rate_type": "Fixed for 2 years", "loan_status": "Active", "payment_status": "Regular", "next_emi_date": "2026-12-12", "relationship_manager": "Karan Shah"},
    {"customer_id": "HL-SYN-005", "name": "Daniel Thomas", "phone": "+91-9000000005", "email": "daniel.thomas@example.com", "property_location": "Kochi, Kerala", "property_type": "Apartment", "loan_account": "HLACC-100005", "loan_amount": 3500000, "outstanding_principal": 2900000, "interest_rate": 9.10, "tenure_months": 180, "remaining_tenure_months": 110, "emi": 35800, "rate_type": "Floating", "loan_status": "Active", "payment_status": "Regular", "next_emi_date": "2026-12-15", "relationship_manager": "Neha Menon"},
    {"customer_id": "HL-SYN-006", "name": "Pooja Singh", "phone": "+91-9000000006", "email": "pooja.singh@example.com", "property_location": "Lucknow, Uttar Pradesh", "property_type": "Independent house", "loan_account": "HLACC-100006", "loan_amount": 6100000, "outstanding_principal": 5300000, "interest_rate": 8.65, "tenure_months": 240, "remaining_tenure_months": 210, "emi": 53200, "rate_type": "Floating", "loan_status": "Active", "payment_status": "Overdue", "next_emi_date": "2026-11-10", "relationship_manager": "Arjun Mishra"},
    {"customer_id": "HL-SYN-007", "name": "Rohan Kapoor", "phone": "+91-9000000007", "email": "rohan.kapoor@example.com", "property_location": "Gurugram, Haryana", "property_type": "Apartment", "loan_account": "HLACC-100007", "loan_amount": 11000000, "outstanding_principal": 9400000, "interest_rate": 8.40, "tenure_months": 300, "remaining_tenure_months": 260, "emi": 85800, "rate_type": "Fixed for 5 years", "loan_status": "Active", "payment_status": "Regular", "next_emi_date": "2026-12-18", "relationship_manager": "Simran Gill"},
    {"customer_id": "HL-SYN-008", "name": "Ananya Bose", "phone": "+91-9000000008", "email": "ananya.bose@example.com", "property_location": "Kolkata, West Bengal", "property_type": "Apartment", "loan_account": "HLACC-100008", "loan_amount": 4200000, "outstanding_principal": 3100000, "interest_rate": 8.90, "tenure_months": 180, "remaining_tenure_months": 125, "emi": 42500, "rate_type": "Floating", "loan_status": "Active", "payment_status": "Regular", "next_emi_date": "2026-12-20", "relationship_manager": "Debika Roy"},
    {"customer_id": "HL-SYN-009", "name": "Karthik Reddy", "phone": "+91-9000000009", "email": "karthik.reddy@example.com", "property_location": "Hyderabad, Telangana", "property_type": "Villa", "loan_account": "HLACC-100009", "loan_amount": 8500000, "outstanding_principal": 6700000, "interest_rate": 8.55, "tenure_months": 240, "remaining_tenure_months": 180, "emi": 73700, "rate_type": "Floating", "loan_status": "Active", "payment_status": "Regular", "next_emi_date": "2026-12-22", "relationship_manager": "Sai Teja"},
    {"customer_id": "HL-SYN-010", "name": "Nisha Gupta", "phone": "+91-9000000010", "email": "nisha.gupta@example.com", "property_location": "Jaipur, Rajasthan", "property_type": "Independent house", "loan_account": "HLACC-100010", "loan_amount": 3900000, "outstanding_principal": 3400000, "interest_rate": 9.05, "tenure_months": 180, "remaining_tenure_months": 140, "emi": 40300, "rate_type": "Floating", "loan_status": "Active", "payment_status": "Regular", "next_emi_date": "2026-12-25", "relationship_manager": "Manish Jain"},
]


def seed_home_loans(database_path=None):
    database = DatabaseConnection(database_path)
    database.execute(
        """CREATE TABLE IF NOT EXISTS home_loans (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            customer_id TEXT UNIQUE NOT NULL,
            name TEXT NOT NULL,
            profile_json TEXT NOT NULL,
            is_synthetic INTEGER NOT NULL DEFAULT 1,
            updated_at TEXT DEFAULT CURRENT_TIMESTAMP
        )"""
    )

    for profile in SYNTHETIC_HOME_LOANS:
        database.execute(
            """INSERT INTO home_loans (customer_id, name, profile_json, is_synthetic)
               VALUES (?, ?, ?, 1)
               ON CONFLICT(customer_id) DO UPDATE SET
               name=excluded.name,
               profile_json=excluded.profile_json,
               is_synthetic=1,
               updated_at=CURRENT_TIMESTAMP""",
            (profile["customer_id"], profile["name"], json.dumps(profile, ensure_ascii=False)),
        )
    seed_sets = (
        ("vehicle_loans", SYNTHETIC_VEHICLE_LOANS),
        ("education_loans", SYNTHETIC_EDUCATION_LOANS),
        ("personal_loans", SYNTHETIC_PERSONAL_LOANS),
        ("small_business_loans", SYNTHETIC_SMALL_BUSINESS_LOANS),
    )
    for table_name, profiles in seed_sets:
        database.execute(
            f"""CREATE TABLE IF NOT EXISTS {table_name} (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                customer_id TEXT UNIQUE NOT NULL,
                name TEXT NOT NULL,
                profile_json TEXT NOT NULL,
                is_synthetic INTEGER NOT NULL DEFAULT 1,
                updated_at TEXT DEFAULT CURRENT_TIMESTAMP
            )"""
        )
        for profile in profiles:
            database.execute(
                f"""INSERT INTO {table_name} (customer_id, name, profile_json, is_synthetic)
                   VALUES (?, ?, ?, 1)
                   ON CONFLICT(customer_id) DO UPDATE SET
                   name=excluded.name,
                   profile_json=excluded.profile_json,
                   is_synthetic=1,
                   updated_at=CURRENT_TIMESTAMP""",
                (profile["customer_id"], profile["name"], json.dumps(profile, ensure_ascii=False)),
            )

    return {
        "home_loans": len(SYNTHETIC_HOME_LOANS),
        "vehicle_loans": len(SYNTHETIC_VEHICLE_LOANS),
        "education_loans": len(SYNTHETIC_EDUCATION_LOANS),
        "personal_loans": len(SYNTHETIC_PERSONAL_LOANS),
        "small_business_loans": len(SYNTHETIC_SMALL_BUSINESS_LOANS),
    }


if __name__ == "__main__":
    counts = seed_home_loans()
    print("Seeded synthetic loan customers: " + ", ".join(f"{key}={value}" for key, value in counts.items()))
