import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')
django.setup()

from django.contrib.auth.models import User
from apps.members.models import Member, SystemNotification, EmailVerificationCode
from apps.savings.models import SharePurchase, SavingsDeposit, SocialFundContribution
from apps.loans.models import Loan, LoanGuarantor, LoanRepayment

print("Clearing transactional and member records...")

# 1. Clear Loans
LoanRepayment.objects.all().delete()
LoanGuarantor.objects.all().delete()
Loan.objects.all().delete()

# 2. Clear Savings & Shares
SharePurchase.objects.all().delete()
SavingsDeposit.objects.all().delete()
SocialFundContribution.objects.all().delete()

# 3. Clear Notifications and OTPs
SystemNotification.objects.all().delete()
EmailVerificationCode.objects.all().delete()

# 4. Clear Members
Member.objects.all().delete()

# 5. Clear non-superuser users
deleted_users = User.objects.filter(is_superuser=False).delete()
print(f"Deleted non-admin users: {deleted_users}")

# 6. Ensure Superuser 'admin' exists and has a known password
admin_user, created = User.objects.get_or_create(username='admin', defaults={
    'email': 'admin@vicoba.co.tz',
    'first_name': 'System',
    'last_name': 'Administrator',
    'is_staff': True,
    'is_superuser': True
})
admin_user.set_password('admin123')
admin_user.is_staff = True
admin_user.is_superuser = True
admin_user.email = 'admin@vicoba.co.tz'
admin_user.save()

print("Superuser 'admin' is ready with password 'admin123' and email 'admin@vicoba.co.tz'.")
print("Remaining users:", [(u.username, u.email, u.is_superuser) for u in User.objects.all()])
print("Remaining members count:", Member.objects.count())
