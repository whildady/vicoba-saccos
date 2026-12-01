from django.db import models
from django.contrib.auth.models import User


class Member(models.Model):
    class Role(models.TextChoices):
        CHAIRPERSON = 'CHAIRPERSON', 'Chairperson (Mwenyekiti)'
        SECRETARY = 'SECRETARY', 'Secretary (Katibu)'
        TREASURER = 'TREASURER', 'Treasurer (Mweka Hazina)'
        MEMBER = 'MEMBER', 'Member (Mwanachama)'

    class Status(models.TextChoices):
        ACTIVE = 'ACTIVE', 'Active (Hai)'
        INACTIVE = 'INACTIVE', 'Inactive (Hajishughulishi)'
        SUSPENDED = 'SUSPENDED', 'Suspended (Amesimamishwa)'

    class Gender(models.TextChoices):
        MALE = 'M', 'Male'
        FEMALE = 'F', 'Female'

    user = models.OneToOneField(User, on_delete=models.CASCADE, null=True, blank=True, related_name='vicoba_profile')
    member_number = models.CharField(max_length=20, unique=True, help_text="e.g. VCB-001 or SAC-001")
    first_name = models.CharField(max_length=50)
    last_name = models.CharField(max_length=50)
    phone_number = models.CharField(max_length=15, help_text="e.g. +255 7XX XXX XXX")
    national_id_nida = models.CharField(max_length=30, blank=True, null=True, help_text="NIDA Number")
    gender = models.CharField(max_length=1, choices=Gender.choices, default=Gender.MALE)
    role = models.CharField(max_length=20, choices=Role.choices, default=Role.MEMBER)
    status = models.CharField(max_length=20, choices=Status.choices, default=Status.ACTIVE)
    
    profile_picture = models.FileField(upload_to='profiles/', blank=True, null=True, help_text="Picha ya Wasifu")
    bio = models.TextField(blank=True, null=True, help_text="Wasifu mfupi wa mwanachama")

    # Custom System Palette / Theme settings per user
    custom_primary_color = models.CharField(max_length=20, default='#38bdf8', blank=True, help_text="Rangi Kuu ya Mfumo (Hex)")
    custom_secondary_color = models.CharField(max_length=20, default='#6366f1', blank=True, help_text="Rangi ya Pili ya Mfumo (Hex)")
    custom_palette_name = models.CharField(max_length=50, default='cyber_cyan', blank=True)

    date_joined = models.DateField()
    emergency_contact_name = models.CharField(max_length=100, blank=True)
    emergency_contact_phone = models.CharField(max_length=15, blank=True)
    notes = models.TextField(blank=True)

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['member_number']
        verbose_name = 'Member'
        verbose_name_plural = 'Members (Wanachama)'

    def __str__(self):
        return f"{self.member_number} - {self.first_name} {self.last_name} ({self.get_role_display()})"

    def save(self, *args, **kwargs):
        if self.phone_number:
            from apps.members.services import normalize_tanzania_phone
            normalized = normalize_tanzania_phone(self.phone_number)
            if normalized:
                self.phone_number = normalized
        super().save(*args, **kwargs)

    @property
    def full_name(self):
        return f"{self.first_name} {self.last_name}"


class SystemNotification(models.Model):
    class NotificationType(models.TextChoices):
        INFO = 'info', 'Taarifa (Info)'
        SUCCESS = 'success', 'Mafanikio (Success)'
        WARNING = 'warning', 'Tahadhari (Warning)'
        DANGER = 'danger', 'Dharura (Danger)'

    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='notifications', null=True, blank=True)
    target_role = models.CharField(max_length=20, choices=Member.Role.choices, null=True, blank=True)
    title = models.CharField(max_length=150)
    message = models.TextField()
    notification_type = models.CharField(max_length=10, choices=NotificationType.choices, default=NotificationType.INFO)
    icon = models.CharField(max_length=50, default='fa-bell', help_text="FontAwesome icon class")
    link = models.CharField(max_length=255, default='', blank=True, help_text="Direct link URL")
    is_read = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    @property
    def msg(self):
        return self.message

    class Meta:
        ordering = ['-created_at']
        verbose_name = 'Arifa ya Mfumo'
        verbose_name_plural = 'Arifa za Mfumo'

    def __str__(self):
        target = self.user.username if self.user else (self.target_role or 'Wote')
        status = 'Imesomwa' if self.is_read else 'Mpya'
        return f"[{status}] {self.title} -> {target}"


class EmailVerificationCode(models.Model):
    """
    Modern Email & SMS OTP / 2FA Verification Engine.
    Generates 6-digit numeric codes with automated expiry and attempt protection.
    Supports both Email and Mobile Phone Number (SMS).
    """
    email = models.CharField(max_length=254, blank=True, default='', db_index=True)
    phone_number = models.CharField(max_length=30, blank=True, default='', db_index=True)
    user = models.ForeignKey(User, on_delete=models.CASCADE, null=True, blank=True, related_name='verification_codes')
    code = models.CharField(max_length=6)
    created_at = models.DateTimeField(auto_now_add=True)
    expires_at = models.DateTimeField()
    is_used = models.BooleanField(default=False)
    attempts = models.IntegerField(default=0)

    class Meta:
        ordering = ['-created_at']
        verbose_name = 'Kodi ya Uthibitisho (OTP)'
        verbose_name_plural = 'Kodi za Uthibitisho (OTPs)'

    def __str__(self):
        status = 'Iliyotumika' if self.is_used else 'Hai'
        target = self.phone_number or self.email or 'N/A'
        return f"{target} - [{self.code}] ({status})"

    def is_valid(self):
        from django.utils import timezone
        return not self.is_used and timezone.now() < self.expires_at and self.attempts < 5


class SupportTicket(models.Model):
    """
    Live Support Ticket & Inquiry System for VICOBA members and visitors.
    Tracks issues, loan questions, technical glitches, and leadership responses.
    """
    class Status(models.TextChoices):
        OPEN = 'OPEN', 'Inasubiri (Open)'
        IN_PROGRESS = 'IN_PROGRESS', 'Inashughulikiwa (In Progress)'
        RESOLVED = 'RESOLVED', 'Imetatuliwa (Resolved)'
        CLOSED = 'CLOSED', 'Imefungwa (Closed)'

    class Priority(models.TextChoices):
        LOW = 'LOW', 'Kawaida (Low)'
        MEDIUM = 'MEDIUM', 'Wastani (Medium)'
        HIGH = 'HIGH', 'Dharura / Muhimu (High)'

    ticket_number = models.CharField(max_length=30, unique=True, editable=False)
    member = models.ForeignKey(Member, on_delete=models.SET_NULL, null=True, blank=True, related_name='support_tickets')
    sender_name = models.CharField(max_length=150)
    phone_number = models.CharField(max_length=30)
    email = models.EmailField(blank=True)
    subject = models.CharField(max_length=200)
    message = models.TextField()
    status = models.CharField(max_length=20, choices=Status.choices, default=Status.OPEN)
    priority = models.CharField(max_length=20, choices=Priority.choices, default=Priority.MEDIUM)
    assigned_to = models.ForeignKey(Member, on_delete=models.SET_NULL, null=True, blank=True, related_name='assigned_tickets')
    admin_response = models.TextField(blank=True, help_text="Jibu rasmi la uongozi")
    responded_by = models.ForeignKey(Member, on_delete=models.SET_NULL, null=True, blank=True, related_name='resolved_tickets')
    responded_at = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-created_at']
        verbose_name = 'Tiketi ya Msaada'
        verbose_name_plural = 'Tiketi za Msaada (Support Tickets)'

    def save(self, *args, **kwargs):
        if not self.ticket_number:
            from django.utils import timezone
            today_str = timezone.now().strftime('%Y%m')
            count = SupportTicket.objects.count() + 1
            self.ticket_number = f"TKT-{today_str}-{count:04d}"
        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.ticket_number} - {self.subject} ({self.get_status_display()})"


# ==================== BIDIRECTIONAL DELETION SYNCHRONIZATION SIGNALS ====================
from django.db.models.signals import post_delete
from django.dispatch import receiver

@receiver(post_delete, sender=Member)
def auto_delete_user_when_member_deleted(sender, instance, **kwargs):
    """
    Guarantees full authority: When a Member is deleted anywhere
    (Django console, Django admin, code, or UI), their linked auth User is also deleted cleanly.
    """
    if instance.user_id:
        try:
            User.objects.filter(id=instance.user_id).delete()
        except Exception:
            pass

@receiver(post_delete, sender=User)
def auto_delete_member_when_user_deleted(sender, instance, **kwargs):
    """
    Guarantees full authority: When an auth User is deleted anywhere
    (Django console, Django admin, or code), their linked Member profile is also deleted cleanly.
    """
    try:
        Member.objects.filter(user_id=instance.id).delete()
    except Exception:
        pass


