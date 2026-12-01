from django.db import models
from decimal import Decimal
from apps.members.models import Member
from apps.savings.models import PaymentMethod


class Loan(models.Model):
    class Status(models.TextChoices):
        PENDING = 'PENDING', 'Pending Approval (Inasubiri Idhini)'
        APPROVED = 'APPROVED', 'Approved (Imeidhinishwa)'
        DISBURSED = 'DISBURSED', 'Disbursed / Active (Imetolewa - Inalipwa)'
        COMPLETED = 'COMPLETED', 'Completed / Paid Off (Imekamilika)'
        DEFAULTED = 'DEFAULTED', 'Defaulted / Overdue (Imecheleweshwa / Deni Sugu)'

    member = models.ForeignKey(Member, on_delete=models.CASCADE, related_name='loans')
    loan_code = models.CharField(max_length=30, unique=True, help_text="e.g. LN-2026-001")
    principal_amount = models.DecimalField(max_digits=12, decimal_places=2, help_text="Amount borrowed in TZS")
    interest_rate_percent = models.DecimalField(max_digits=5, decimal_places=2, default=Decimal('10.00'), help_text="Flat interest % (e.g. 10%)")
    duration_months = models.PositiveIntegerField(default=3, help_text="Loan duration in months")
    
    interest_amount = models.DecimalField(max_digits=12, decimal_places=2, editable=False, default=Decimal('0.00'))
    total_payable = models.DecimalField(max_digits=12, decimal_places=2, editable=False, default=Decimal('0.00'))
    remaining_balance = models.DecimalField(max_digits=12, decimal_places=2, editable=False, default=Decimal('0.00'))
    
    status = models.CharField(max_length=20, choices=Status.choices, default=Status.PENDING)
    purpose = models.CharField(max_length=255, help_text="e.g. Business expansion, Agriculture, School fees")
    
    application_date = models.DateField(auto_now_add=True)
    disbursement_date = models.DateField(null=True, blank=True)
    due_date = models.DateField(null=True, blank=True)
    
    notes = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-created_at']
        verbose_name = 'Loan'
        verbose_name_plural = 'Loans (Mikopo)'

    def save(self, *args, **kwargs):
        # Calculate interest and total payable
        if not self.interest_amount:
            self.interest_amount = (self.principal_amount * (self.interest_rate_percent / Decimal('100.00'))).quantize(Decimal('0.01'))
        if not self.total_payable:
            self.total_payable = self.principal_amount + self.interest_amount
        if self.remaining_balance is None or self._state.adding:
            self.remaining_balance = self.total_payable
        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.loan_code} - {self.member.full_name} (TZS {self.principal_amount:,.0f} | {self.get_status_display()})"


class LoanGuarantor(models.Model):
    """
    Wadhamini wa Mkopo: Other members guaranteeing the loan with their shares.
    """
    loan = models.ForeignKey(Loan, on_delete=models.CASCADE, related_name='guarantors')
    guarantor = models.ForeignKey(Member, on_delete=models.CASCADE, related_name='guaranteed_loans')
    amount_guaranteed = models.DecimalField(max_digits=12, decimal_places=2, help_text="TZS guaranteed")
    is_approved_by_guarantor = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ('loan', 'guarantor')
        verbose_name = 'Loan Guarantor'
        verbose_name_plural = 'Loan Guarantors (Wadhamini wa Mkopo)'

    def __str__(self):
        return f"{self.guarantor.full_name} guarantees TZS {self.amount_guaranteed:,.0f} for {self.loan.loan_code}"


class LoanRepayment(models.Model):
    """
    Malipo ya Mkopo: Individual repayment installment.
    """
    loan = models.ForeignKey(Loan, on_delete=models.CASCADE, related_name='repayments')
    amount_paid = models.DecimalField(max_digits=12, decimal_places=2, help_text="Amount in TZS")
    payment_date = models.DateField()
    payment_method = models.CharField(max_length=20, choices=PaymentMethod.choices, default=PaymentMethod.MPESA)
    reference_code = models.CharField(max_length=50, blank=True, help_text="M-Pesa / Bank Reference")
    notes = models.CharField(max_length=255, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-payment_date']
        verbose_name = 'Loan Repayment'
        verbose_name_plural = 'Loan Repayments (Marejesho ya Mkopo)'

    def save(self, *args, **kwargs):
        is_new = self._state.adding
        super().save(*args, **kwargs)
        if is_new:
            # Reduce remaining loan balance
            self.loan.remaining_balance = max(Decimal('0.00'), self.loan.remaining_balance - self.amount_paid)
            if self.loan.remaining_balance <= Decimal('0.00'):
                self.loan.status = Loan.Status.COMPLETED
            elif self.loan.status == Loan.Status.APPROVED:
                self.loan.status = Loan.Status.DISBURSED
            self.loan.save()

    def __str__(self):
        return f"{self.loan.loan_code} - Repayment TZS {self.amount_paid:,.0f} on {self.payment_date}"


class MeetingSession(models.Model):
    """
    Vikao vya VICOBA (Meeting Sessions):
    Regular weekly or monthly assembly where shares are bought, loans given, and minutes taken.
    """
    session_number = models.PositiveIntegerField(help_text="Namba ya Kikao, mfano: 1, 2, 3")
    title = models.CharField(max_length=150, help_text="e.g. Kikao cha Kawaida cha Wiki ya 12")
    meeting_date = models.DateField()
    agenda = models.TextField(blank=True, help_text="Ajenda Kuu za Kikao")
    minutes = models.TextField(blank=True, help_text="Muhtasari wa Kikao (Minutes)")
    
    total_attendance = models.PositiveIntegerField(default=0, editable=False)
    created_by = models.ForeignKey(Member, on_delete=models.SET_NULL, null=True, blank=True, related_name='created_sessions')
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-meeting_date', '-session_number']
        verbose_name = 'Kikao cha VICOBA'
        verbose_name_plural = 'Vikao vya VICOBA (Meetings)'

    def __str__(self):
        return f"Kikao #{self.session_number}: {self.title} ({self.meeting_date})"


class MeetingAttendance(models.Model):
    """
    Mahudhurio ya Wanachama Kikaoni (Meeting Attendance):
    Tracks presence, late arrivals, and unexcused absences (which incur fines).
    """
    class Status(models.TextChoices):
        PRESENT = 'PRESENT', 'Amehudhuria (Present)'
        LATE = 'LATE', 'Amechelewa (Late)'
        ABSENT_APOLOGY = 'ABSENT_APOLOGY', 'Hajahudhuria - Ana Udhuru (Excused)'
        ABSENT_UNEXCUSED = 'ABSENT_UNEXCUSED', 'Hajahudhuria - Hana Ruhusa (Unexcused)'

    session = models.ForeignKey(MeetingSession, on_delete=models.CASCADE, related_name='attendances')
    member = models.ForeignKey(Member, on_delete=models.CASCADE, related_name='meeting_attendances')
    status = models.CharField(max_length=20, choices=Status.choices, default=Status.PRESENT)
    notes = models.CharField(max_length=255, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ('session', 'member')
        ordering = ['member__member_number']
        verbose_name = 'Mahudhurio ya Mwanachama'
        verbose_name_plural = 'Mahudhurio ya Vikao (Attendance)'

    def __str__(self):
        return f"{self.session.title} - {self.member.full_name}: {self.get_status_display()}"

