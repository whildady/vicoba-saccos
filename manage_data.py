import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')
django.setup()

from django.contrib.auth.models import User
from apps.members.models import Member

print("=== CURRENT USERS ===")
for u in User.objects.all():
    print(f"ID: {u.id}, Username: {u.username}, Email: '{u.email}', Superuser: {u.is_superuser}, Staff: {u.is_staff}")

print("\n=== CURRENT MEMBERS ===")
for m in Member.objects.all():
    print(f"ID: {m.id}, Number: {m.member_number}, Name: {m.first_name} {m.last_name}, Role: {m.role}, Phone: {m.phone_number}, User: {m.user_id}")
