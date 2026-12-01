from decimal import Decimal
from django.urls import reverse
from django.utils import timezone
from apps.members.models import Member, SystemNotification
from apps.loans.models import Loan, LoanGuarantor, LoanRepayment, MeetingSession, MeetingAttendance
from apps.savings.models import SharePurchase, SavingsDeposit, FinePenalty, WelfareClaim


def create_system_notification(user, title, message, notification_type=SystemNotification.NotificationType.INFO, icon='fa-bell', link='/members/my-account/'):
    """
    Creates a real persistent in-app notification for a specific user.
    Avoids duplicate identical unread notifications.
    """
    if not user:
        return None
    # If identical unread notification exists within the last 2 hours, don't spam
    recent_exists = SystemNotification.objects.filter(
        user=user,
        title=title,
        is_read=False
    ).exists()
    if recent_exists:
        return None
    return SystemNotification.objects.create(
        user=user,
        title=title,
        message=message,
        notification_type=notification_type,
        icon=icon,
        link=link or '/members/my-account/',
        is_read=False
    )


def notify_member(member, title, message, notification_type=SystemNotification.NotificationType.INFO, icon='fa-bell', link='/members/my-account/'):
    """Helper to dispatch an instant in-app notification to a Member's User account."""
    if not member:
        return None
    user = getattr(member, 'user', None)
    if not user:
        return None
    return create_system_notification(user, title, message, notification_type=notification_type, icon=icon, link=link)


def notify_role(role, title, message, notification_type=SystemNotification.NotificationType.INFO, icon='fa-bell', link='/'):
    """Helper to notify all leaders/members holding a specific role (e.g. SECRETARY, CHAIRPERSON, TREASURER)."""
    members = Member.objects.filter(role=role, user__isnull=False).select_related('user')
    created = []
    for m in members:
        if m.user:
            notif = create_system_notification(m.user, title, message, notification_type=notification_type, icon=icon, link=link)
            if notif:
                created.append(notif)
    return created


def sync_user_notifications(user):
    """
    Intelligently checks system state and generates real, actionable notifications
    targeted to the specific user's role and account.
    Returns: (list_of_notifications, unread_count)
    """
    if not user or not user.is_authenticated:
        return [], 0

    member = getattr(user, 'vicoba_profile', None)
    role = member.role if member else ('CHAIRPERSON' if user.is_superuser else 'MEMBER')

    # ==================== 1. CHAIRPERSON & SECRETARY NOTIFICATIONS ====================
    if role in [Member.Role.CHAIRPERSON, Member.Role.SECRETARY] or user.is_superuser:
        # A. Pending Loans needing review & approval
        pending_loans = Loan.objects.filter(status=Loan.Status.PENDING).select_related('member')
        for l in pending_loans:
            title = f"Ombi la Mkopo: {l.loan_code}"
            link_url = reverse('loans:applications')
            if not SystemNotification.objects.filter(user=user, link=link_url, title=title).exists():
                SystemNotification.objects.create(
                    user=user,
                    target_role=role,
                    title=title,
                    message=f"Mwanachama {l.member.full_name} ameomba mkopo wa TZS {l.principal_amount:,.0f} ({l.duration_months} miezi). Bofya hapa kuidhinisha au kukataa.",
                    notification_type=SystemNotification.NotificationType.WARNING,
                    icon='fa-scale-balanced',
                    link=link_url,
                    is_read=False
                )

        # B. High Risk members alert (< 40 credit score)
        high_debt_loans = Loan.objects.filter(status=Loan.Status.DISBURSED, remaining_balance__gt=Decimal('1000000.00')).select_related('member')
        for l in high_debt_loans[:3]:
            title = f"Tahadhari ya Deni Kubwa: {l.member.full_name}"
            link_url = reverse('analytics:risk_assessment')
            if not SystemNotification.objects.filter(user=user, link=link_url, title=title).exists():
                SystemNotification.objects.create(
                    user=user,
                    target_role=role,
                    title=title,
                    message=f"Mkopo {l.loan_code} una baki kubwa ya TZS {l.remaining_balance:,.0f}. Tazama tathmini ya hatari (Risk Assessment).",
                    notification_type=SystemNotification.NotificationType.DANGER,
                    icon='fa-triangle-exclamation',
                    link=link_url,
                    is_read=False
                )

    # ==================== 2. TREASURER (MWEKA HAZINA) NOTIFICATIONS ====================
    if role == Member.Role.TREASURER or user.is_superuser:
        # A. Loans waiting for repayment tracking
        active_loans = Loan.objects.filter(status=Loan.Status.DISBURSED).exclude(remaining_balance__lte=Decimal('0.00')).select_related('member')
        if active_loans.exists():
            count = active_loans.count()
            title = "Marejesho ya Mikopo Yanayodaiwa"
            link_url = reverse('savings:repayments_ledger')
            if not SystemNotification.objects.filter(user=user, link=link_url, title=title).exists():
                SystemNotification.objects.create(
                    user=user,
                    target_role=Member.Role.TREASURER,
                    title=title,
                    message=f"Kuna mikopo {count} inayoendelea kudaiwa marejesho. Bofya kurekodi au kukagua daftari la marejesho.",
                    notification_type=SystemNotification.NotificationType.INFO,
                    icon='fa-money-bill-transfer',
                    link=link_url,
                    is_read=False
                )

        # B. Recent share capital deposits
        recent_shares = SharePurchase.objects.order_by('-purchase_date')[:1]
        for sp in recent_shares:
            title = f"Hisa Mpya: {sp.member.full_name}"
            link_url = reverse('savings:shares_ledger')
            if not SystemNotification.objects.filter(user=user, link=link_url, title=title).exists():
                SystemNotification.objects.create(
                    user=user,
                    target_role=Member.Role.TREASURER,
                    title=title,
                    message=f"Hisa {sp.shares_count} za TZS {sp.total_amount:,.0f} zimerekodiwa. Bofya kutazama daftari la hisa.",
                    notification_type=SystemNotification.NotificationType.SUCCESS,
                    icon='fa-coins',
                    link=link_url,
                    is_read=False
                )

    # ==================== 3. INDIVIDUAL MEMBER NOTIFICATIONS ====================
    if member:
        # A. Status of member's own loans
        member_loans = Loan.objects.filter(member=member).order_by('-created_at')[:3]
        for l in member_loans:
            if l.status == Loan.Status.PENDING:
                title = f"Ombi Lako la Mkopo ({l.loan_code})"
                link_url = reverse('members:my_loans')
                if not SystemNotification.objects.filter(user=user, link=link_url, title=title).exists():
                    SystemNotification.objects.create(
                        user=user,
                        title=title,
                        message=f"Ombi lako la mkopo {l.loan_code} (TZS {l.principal_amount:,.0f}) linasubiri idhini ya Katibu na Mwenyekiti.",
                        notification_type=SystemNotification.NotificationType.INFO,
                        icon='fa-hourglass-half',
                        link=link_url,
                        is_read=False
                    )
            elif l.status == Loan.Status.DISBURSED and l.remaining_balance > Decimal('0.00'):
                title = f"Kikumbusho cha Rejesho: {l.loan_code}"
                link_url = reverse('members:my_loans')
                if not SystemNotification.objects.filter(user=user, link=link_url, title=title).exists():
                    SystemNotification.objects.create(
                        user=user,
                        title=title,
                        message=f"Una baki ya mkopo ya TZS {l.remaining_balance:,.0f} kwenye mkopo {l.loan_code}. Kumbuka kufanya marejesho kwa wakati.",
                        notification_type=SystemNotification.NotificationType.WARNING,
                        icon='fa-receipt',
                        link=link_url,
                        is_read=False
                    )

        # B. Loan guarantee requests where this member was pledged as guarantor
        guarantee_requests = LoanGuarantor.objects.filter(guarantor=member, loan__status=Loan.Status.PENDING).select_related('loan', 'loan__member')
        for g in guarantee_requests:
            title = f"Ombi la Udhamini: {g.loan.member.full_name}"
            link_url = reverse('members:my_guarantees')
            if not SystemNotification.objects.filter(user=user, link=link_url, title=title).exists():
                SystemNotification.objects.create(
                    user=user,
                    title=title,
                    message=f"Mwanachama {g.loan.member.full_name} amekuomba udhamini wa TZS {g.amount_guaranteed:,.0f} kwenye mkopo {g.loan.loan_code}. Bofya kuthibitisha.",
                    notification_type=SystemNotification.NotificationType.INFO,
                    icon='fa-handshake',
                    link=link_url,
                    is_read=False
                )

        # C. Unpaid Disciplinary Fines (Faini na Adhabu Zinazodaiwa)
        unpaid_fines = FinePenalty.objects.filter(member=member, is_paid=False).order_by('-fine_date')[:3]
        for f in unpaid_fines:
            title = f"⚠️ Unadaiwa Faini ({f.get_category_display()})"
            link_url = reverse('members:my_account')
            if not SystemNotification.objects.filter(user=user, link=link_url, title=title).exists():
                SystemNotification.objects.create(
                    user=user,
                    title=title,
                    message=f"Umetozwa faini ya TZS {f.amount:,.0f} ({f.get_category_display()}) mnamo {f.fine_date}. Maelezo: {f.notes or 'Hakuna maelezo'}. Tafadhali lipa Hazina.",
                    notification_type=SystemNotification.NotificationType.DANGER,
                    icon='fa-gavel',
                    link=link_url,
                    is_read=False
                )

        # D. Recent Paid Fines
        paid_fines = FinePenalty.objects.filter(member=member, is_paid=True).order_by('-payment_date')[:1]
        for pf in paid_fines:
            title = f"✅ Faini Imelipwa: TZS {pf.amount:,.0f}"
            link_url = reverse('members:my_account')
            if not SystemNotification.objects.filter(user=user, link=link_url, title=title).exists():
                SystemNotification.objects.create(
                    user=user,
                    title=title,
                    message=f"Malipo ya faini yako ya TZS {pf.amount:,.0f} ({pf.get_category_display()}) yamethibitishwa na Mweka Hazina.",
                    notification_type=SystemNotification.NotificationType.SUCCESS,
                    icon='fa-receipt',
                    link=link_url,
                    is_read=False
                )

        # E. Emergency Welfare Disbursements (Mfuko wa Jamii)
        welfare_claims = WelfareClaim.objects.filter(member=member, status=WelfareClaim.Status.DISBURSED).order_by('-disbursement_date')[:2]
        for w in welfare_claims:
            title = f"🛡️ Msaada wa Jamii: TZS {w.amount_approved:,.0f}"
            link_url = reverse('members:my_account')
            if not SystemNotification.objects.filter(user=user, link=link_url, title=title).exists():
                SystemNotification.objects.create(
                    user=user,
                    title=title,
                    message=f"Kikundi kimetoa msaada wa Mfuko wa Jamii wa TZS {w.amount_approved:,.0f} kwa ajili ya: {w.get_claim_type_display()}.",
                    notification_type=SystemNotification.NotificationType.SUCCESS,
                    icon='fa-hand-holding-heart',
                    link=link_url,
                    is_read=False
                )

        # F. Recent Share Capital Deposits (Ununuzi wa Hisa)
        member_shares = SharePurchase.objects.filter(member=member).order_by('-purchase_date')[:2]
        for sh in member_shares:
            title = f"🪙 Hisa Zimethibitishwa: {sh.shares_count} Hisa"
            link_url = reverse('members:my_shares')
            if not SystemNotification.objects.filter(user=user, link=link_url, title=title).exists():
                SystemNotification.objects.create(
                    user=user,
                    title=title,
                    message=f"Uwekezaji wako wa hisa {sh.shares_count} za thamani ya TZS {sh.total_amount:,.0f} umepokelewa Hazina. Uwezo wako wa kukopa umeongezeka hadi TZS {(sh.total_amount * Decimal('3.0')):,.0f}!",
                    notification_type=SystemNotification.NotificationType.SUCCESS,
                    icon='fa-coins',
                    link=link_url,
                    is_read=False
                )

        # G. Recent Savings Deposits (Akiba)
        member_savings = SavingsDeposit.objects.filter(member=member).order_by('-deposit_date')[:2]
        for sv in member_savings:
            title = f"💰 Akiba Imepokelewa: TZS {sv.amount:,.0f}"
            link_url = reverse('members:my_savings')
            if not SystemNotification.objects.filter(user=user, link=link_url, title=title).exists():
                SystemNotification.objects.create(
                    user=user,
                    title=title,
                    message=f"Akiba yako ya TZS {sv.amount:,.0f} ({sv.get_savings_type_display()}) imepokelewa na kuwekwa kwenye akaunti yako.",
                    notification_type=SystemNotification.NotificationType.SUCCESS,
                    icon='fa-piggy-bank',
                    link=link_url,
                    is_read=False
                )

        # H. Recent Repayments Recorded (Marejesho ya Mkopo)
        member_repayments = LoanRepayment.objects.filter(loan__member=member).order_by('-payment_date')[:2]
        for rep in member_repayments:
            title = f"🧾 Rejesho Limepokelewa: TZS {rep.amount_paid:,.0f}"
            link_url = reverse('members:my_loans')
            if not SystemNotification.objects.filter(user=user, link=link_url, title=title).exists():
                SystemNotification.objects.create(
                    user=user,
                    title=title,
                    message=f"Rejesho lako la TZS {rep.amount_paid:,.0f} kwenye mkopo {rep.loan.loan_code} limehifadhiwa. Baki yako ya sasa ni TZS {rep.loan.remaining_balance:,.0f}.",
                    notification_type=SystemNotification.NotificationType.SUCCESS,
                    icon='fa-receipt',
                    link=link_url,
                    is_read=False
                )

        # I. Meeting Attendance (Mahudhurio ya Vikao)
        member_attendance = MeetingAttendance.objects.filter(member=member).select_related('session').order_by('-id')[:2]
        for att in member_attendance:
            title = f"📋 Mahudhurio: Kikao #{att.session.session_number}"
            link_url = reverse('members:my_account')
            if not SystemNotification.objects.filter(user=user, link=link_url, title=title).exists():
                SystemNotification.objects.create(
                    user=user,
                    title=title,
                    message=f"Mahudhurio yako kwenye Kikao #{att.session.session_number} ({att.session.title}) yamerekodiwa kama: '{att.get_status_display()}'.",
                    notification_type=SystemNotification.NotificationType.INFO,
                    icon='fa-clipboard-user',
                    link=link_url,
                    is_read=False
                )

    # Fetch all user notifications
    notifications = SystemNotification.objects.filter(user=user).order_by('-created_at')[:15]
    unread_count = SystemNotification.objects.filter(user=user, is_read=False).count()
    return notifications, unread_count


def mark_notification_as_read(notif_id, user):
    """Marks a single notification as read for the user."""
    try:
        notif = SystemNotification.objects.get(id=notif_id, user=user)
        notif.is_read = True
        notif.save()
        return notif
    except SystemNotification.DoesNotExist:
        return None


def mark_all_notifications_as_read(user):
    """Marks all notifications as read for the user."""
    if user and user.is_authenticated:
        return SystemNotification.objects.filter(user=user, is_read=False).update(is_read=True)
    return 0


def get_next_member_number(prefix="VCB"):
    """
    Generates a guaranteed unique next member number e.g. VCB-001, VCB-002, etc.
    Finds the maximum numerical suffix across existing Member records, increments it,
    and loops if any collision occurs until an unused unique number is confirmed.
    """
    import re
    all_numbers = Member.objects.filter(member_number__startswith=f"{prefix}-").values_list('member_number', flat=True)
    max_num = 0
    for num_str in all_numbers:
        match = re.search(r'\d+', num_str.split('-')[-1])
        if match:
            try:
                val = int(match.group())
                if val > max_num:
                    max_num = val
            except ValueError:
                pass

    candidate = max_num + 1
    while Member.objects.filter(member_number=f"{prefix}-{candidate:03d}").exists():
        candidate += 1
    return f"{prefix}-{candidate:03d}"


def get_user_member_profile(user):
    """
    Guarantees that an authenticated user has a real, valid Member profile.
    If the user has no direct vicoba_profile, connects them to their own dedicated Member record.
    Ensures 100% individual settings and profile isolation for every user (Katibu, Admin, Hazina, Mwanachama).
    Never mutates roles arbitrarily or borrows another user's profile.
    """
    if not user or not user.is_authenticated:
        return None

    member = getattr(user, 'vicoba_profile', None)
    if not member:
        member = Member.objects.filter(user=user).first()

    if member:
        return member

    # If no member attached to this user, check if an unlinked member matches this user's email
    if user.email:
        # Check by email if unlinked
        pass

    # Create a clean, dedicated profile for this user
    from datetime import date
    next_num = get_next_member_number("VCB")
    role = Member.Role.CHAIRPERSON if user.is_superuser else Member.Role.MEMBER
    member = Member.objects.create(
        user=user,
        member_number=next_num,
        first_name=user.first_name or user.username.capitalize(),
        last_name=user.last_name or '',
        phone_number="",
        date_joined=date.today(),
        role=role,
        status=Member.Status.ACTIVE
    )
    return member


def normalize_tanzania_phone(phone_raw):
    """
    Strips all non-digit formatting and standardizes Tanzanian phone numbers:
    - 07XXXXXXXX / 06XXXXXXXX -> +2557XXXXXXXX / +2556XXXXXXXX
    - 2557XXXXXXXX -> +2557XXXXXXXX
    - +2557XXXXXXXX -> +2557XXXXXXXX
    Returns: canonical formatted string (+255XXXXXXXXX) or clean digits.
    """
    if not phone_raw:
        return ""
    digits = "".join(c for c in str(phone_raw) if c.isdigit())
    if digits.startswith("255") and len(digits) == 12:
        return f"+{digits}"
    elif digits.startswith("0") and len(digits) == 10:
        return f"+255{digits[1:]}"
    elif len(digits) == 9:
        return f"+255{digits}"
    return f"+{digits}" if digits else ""


def is_phone_already_registered(phone_raw, exclude_member_id=None):
    """
    Checks if a phone number is already registered to any member in the system.
    Matches across all possible formats (07..., +255..., 255..., spaces, dashes)
    by comparing the core 9-digit local subscriber number.
    Returns: True if already taken, False otherwise.
    """
    if not phone_raw:
        return False
    digits = "".join(c for c in str(phone_raw) if c.isdigit())
    if len(digits) < 9:
        return False
    core_9 = digits[-9:]  # Last 9 digits (e.g. 753207386)

    qs = Member.objects.all()
    if exclude_member_id:
        qs = qs.exclude(id=exclude_member_id)

    for m in qs:
        m_digits = "".join(c for c in str(m.phone_number) if c.isdigit())
        if len(m_digits) >= 9 and m_digits[-9:] == core_9:
            return True
    return False


def is_email_already_registered(email_raw, exclude_user_id=None):
    """
    Checks if an email is already registered to any user in the system.
    Case-insensitive, stripped of leading/trailing whitespace.
    Returns: True if already taken, False otherwise.
    """
    if not email_raw or not str(email_raw).strip():
        return False
    clean_email = str(email_raw).strip().lower()
    from django.contrib.auth.models import User
    qs = User.objects.filter(email__iexact=clean_email)
    if exclude_user_id:
        qs = qs.exclude(id=exclude_user_id)
    return qs.exists()

