import os
import django
from decimal import Decimal
from datetime import date, timedelta

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')
django.setup()

from apps.members.models import Member
from apps.savings.models import SharePurchase, SavingsDeposit, SocialFundContribution, PaymentMethod
from apps.loans.models import Loan, LoanGuarantor, LoanRepayment

print("Populating Tanzanian VICOBA sample seed data...")

# 1. Create Members
members_data = [
    {
        "member_number": "VCB-001",
        "first_name": "Juma",
        "last_name": "Ally",
        "phone_number": "+255712345678",
        "national_id_nida": "19850101-12345-00001-21",
        "gender": Member.Gender.MALE,
        "role": Member.Role.CHAIRPERSON,
        "status": Member.Status.ACTIVE,
        "date_joined": date(2025, 1, 15),
    },
    {
        "member_number": "VCB-002",
        "first_name": "Asha",
        "last_name": "Ramadhani",
        "phone_number": "+255754987654",
        "national_id_nida": "19900214-54321-00002-18",
        "gender": Member.Gender.FEMALE,
        "role": Member.Role.TREASURER,
        "status": Member.Status.ACTIVE,
        "date_joined": date(2025, 1, 15),
    },
    {
        "member_number": "VCB-003",
        "first_name": "Baraka",
        "last_name": "Mwita",
        "phone_number": "+255788112233",
        "national_id_nida": "19881130-99887-00003-30",
        "gender": Member.Gender.MALE,
        "role": Member.Role.SECRETARY,
        "status": Member.Status.ACTIVE,
        "date_joined": date(2025, 2, 1),
    },
    {
        "member_number": "VCB-004",
        "first_name": "Neema",
        "last_name": "Christopher",
        "phone_number": "+255655443322",
        "national_id_nida": "19950720-33445-00004-14",
        "gender": Member.Gender.FEMALE,
        "role": Member.Role.MEMBER,
        "status": Member.Status.ACTIVE,
        "date_joined": date(2025, 6, 10),
    },
    {
        "member_number": "VCB-005",
        "first_name": "Emmanuel",
        "last_name": "Joseph",
        "phone_number": "+255762998877",
        "national_id_nida": "19920315-77665-00005-22",
        "gender": Member.Gender.MALE,
        "role": Member.Role.MEMBER,
        "status": Member.Status.ACTIVE,
        "date_joined": date(2025, 9, 1),
    },
]

created_members = {}
for m in members_data:
    obj, _ = Member.objects.get_or_create(member_number=m['member_number'], defaults=m)
    created_members[m['member_number']] = obj

# 2. Add Shares (Hisa) - 1 share = 10,000 TZS
shares_data = [
    ("VCB-001", 50, "QKJ19283JS"),  # TZS 500,000
    ("VCB-002", 45, "PMZ83749LK"),  # TZS 450,000
    ("VCB-003", 35, "TGP77218MN"),  # TZS 350,000
    ("VCB-004", 20, "AIR91823PP"),  # TZS 200,000
    ("VCB-005", 10, "CSH0019288"),  # TZS 100,000
]

for m_num, count, ref in shares_data:
    m = created_members[m_num]
    if not SharePurchase.objects.filter(member=m).exists():
        SharePurchase.objects.create(
            member=m,
            shares_count=count,
            unit_price=Decimal('10000.00'),
            purchase_date=date(2026, 1, 10),
            payment_method=PaymentMethod.MPESA,
            reference_code=ref
        )

# 3. Add Social Fund (Mfuko wa Jamii)
for m in created_members.values():
    if not SocialFundContribution.objects.filter(member=m).exists():
        SocialFundContribution.objects.create(
            member=m,
            amount=Decimal('5000.00'),
            contribution_date=date(2026, 2, 1),
            payment_method=PaymentMethod.CASH
        )

# 4. Add Loans (Mikopo)
# Juma: Took a 1,000,000 loan and fully paid it off
if not Loan.objects.filter(loan_code="LN-2026-001").exists():
    l1 = Loan.objects.create(
        member=created_members["VCB-001"],
        loan_code="LN-2026-001",
        principal_amount=Decimal('1000000.00'),
        interest_rate_percent=Decimal('10.00'),
        duration_months=3,
        purpose="Kilimo cha Mpunga (Rice farming)",
        disbursement_date=date(2026, 1, 15),
        due_date=date(2026, 4, 15),
        status=Loan.Status.COMPLETED,
        remaining_balance=Decimal('0.00')
    )
    LoanRepayment.objects.create(
        loan=l1,
        amount_paid=Decimal('1100000.00'),
        payment_date=date(2026, 4, 10),
        payment_method=PaymentMethod.MPESA,
        reference_code="REP-992817"
    )

# Asha: Took an 800,000 loan, currently active and repaying
if not Loan.objects.filter(loan_code="LN-2026-002").exists():
    l2 = Loan.objects.create(
        member=created_members["VCB-002"],
        loan_code="LN-2026-002",
        principal_amount=Decimal('800000.00'),
        interest_rate_percent=Decimal('10.00'),
        duration_months=3,
        purpose="Upanuzi wa Duka la Dawa (Pharmacy expansion)",
        disbursement_date=date(2026, 2, 1),
        due_date=date(2026, 5, 1),
        status=Loan.Status.DISBURSED,
        remaining_balance=Decimal('440000.00')
    )
    LoanRepayment.objects.create(
        loan=l2,
        amount_paid=Decimal('440000.00'),
        payment_date=date(2026, 3, 1),
        payment_method=PaymentMethod.TIGO_PESA,
        reference_code="REP-110293"
    )

# Emmanuel: Took a 300,000 loan, overdue / defaulted
if not Loan.objects.filter(loan_code="LN-2026-003").exists():
    Loan.objects.create(
        member=created_members["VCB-005"],
        loan_code="LN-2026-003",
        principal_amount=Decimal('300000.00'),
        interest_rate_percent=Decimal('10.00'),
        duration_months=2,
        purpose="Mtaji wa Bodaboda",
        disbursement_date=date(2025, 10, 1),
        due_date=date(2025, 12, 1),
        status=Loan.Status.DEFAULTED,
        remaining_balance=Decimal('330000.00')
    )

print("Demo seed data created successfully!")
