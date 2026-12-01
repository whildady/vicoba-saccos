from django.db import models
from decimal import Decimal
from apps.members.models import Member


class PaymentMethod(models.TextChoices):
    MPESA = 'MPESA', 'M-Pesa'
    TIGO_PESA = 'TIGO_PESA', 'Tigo Pesa (Mixx)'
    AIRTEL_MONEY = 'AIRTEL', 'Airtel Money'
    HALOPESA = 'HALOPESA', 'HaloPesa'
    BANK = 'BANK', 'Bank Transfer / NMB / CRDB'
    CASH = 'CASH', 'Cash (Fedha Taslimu)'


class SharePurchase(models.Model):
    """
    Hisa (Shares): Core equity of the member in VICOBA.
    Determines loan limits and year-end dividend (Gawio).
    """
    member = models.ForeignKey(Member, on_delete=models.CASCADE, related_name='share_purchases')
    shares_count = models.PositiveIntegerField(help_text="Number of shares bought")
    unit_price = models.DecimalField(max_digits=12, decimal_places=2, default=Decimal('10000.00'), help_text="TZS per share")
    total_amount = models.DecimalField(max_digits=12, decimal_places=2, editable=False)
    purchase_date = models.DateField()
    payment_method = models.CharField(max_length=20, choices=PaymentMethod.choices, default=PaymentMethod.MPESA)
    reference_code = models.CharField(max_length=50, blank=True, help_text="e.g. M-Pesa Transaction ID: QKJ82348JS")
    notes = models.CharField(max_length=255, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-purchase_date']
        verbose_name = 'Share Purchase'
        verbose_name_plural = 'Share Purchases (Ununuzi wa Hisa)'

    def save(self, *args, **kwargs):
        self.total_amount = Decimal(self.shares_count) * self.unit_price
        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.member.member_number} - {self.shares_count} Shares (TZS {self.total_amount:,.0f}) on {self.purchase_date}"


class SavingsDeposit(models.Model):
    """
    Akiba: Regular and voluntary savings deposits.
    """
    class SavingsType(models.TextChoices):
        MANDATORY = 'MANDATORY', 'Mandatory Savings (Akiba ya Lazima)'
        VOLUNTARY = 'VOLUNTARY', 'Voluntary Savings (Akiba ya Hiari)'

    member = models.ForeignKey(Member, on_delete=models.CASCADE, related_name='savings_deposits')
    amount = models.DecimalField(max_digits=12, decimal_places=2, help_text="Amount in TZS")
    savings_type = models.CharField(max_length=20, choices=SavingsType.choices, default=SavingsType.MANDATORY)
    deposit_date = models.DateField()
    payment_method = models.CharField(max_length=20, choices=PaymentMethod.choices, default=PaymentMethod.MPESA)
    reference_code = models.CharField(max_length=50, blank=True)
    notes = models.CharField(max_length=255, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-deposit_date']
        verbose_name = 'Savings Deposit'
        verbose_name_plural = 'Savings Deposits (Akiba)'

    def __str__(self):
        return f"{self.member.member_number} - TZS {self.amount:,.0f} ({self.get_savings_type_display()}) on {self.deposit_date}"


class SocialFundContribution(models.Model):
    """
    Mfuko wa Jamii (Social / Welfare Fund): Fixed emergency contributions.
    """
    member = models.ForeignKey(Member, on_delete=models.CASCADE, related_name='social_fund_contributions')
    amount = models.DecimalField(max_digits=10, decimal_places=2, default=Decimal('2000.00'), help_text="TZS")
    contribution_date = models.DateField()
    payment_method = models.CharField(max_length=20, choices=PaymentMethod.choices, default=PaymentMethod.CASH)
    reference_code = models.CharField(max_length=50, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-contribution_date']
        verbose_name = 'Social Fund Contribution'
        verbose_name_plural = 'Social Fund (Mfuko wa Jamii)'

    def __str__(self):
        return f"{self.member.member_number} - Mfuko wa Jamii TZS {self.amount:,.0f} on {self.contribution_date}"


class FinePenalty(models.Model):
    """
    Faini na Adhabu (Fines & Penalties):
    Disciplinary system in VICOBA for late meetings, missing repayments, unexcused absence, etc.
    Proceeds contribute to the group's annual profit pool (Kuvunja Kibubu).
    """
    class Category(models.TextChoices):
        LATE_MEETING = 'LATE_MEETING', 'Kuchelewa Kikao (Late Meeting)'
        ABSENT_MEETING = 'ABSENT_MEETING', 'Kutohudhuria Kikao (Unexcused Absence)'
        LATE_REPAYMENT = 'LATE_REPAYMENT', 'Kuchelewa Marejesho (Late Loan Repayment)'
        NO_SHARES = 'NO_SHARES', 'Kutonunua Hisa za Lazima (Failure to Buy Shares)'
        UNIFORM_DISCIPLINE = 'UNIFORM_DISCIPLINE', 'Sare / Utovu wa Nidhamu (Uniform/Discipline)'
        OTHER = 'OTHER', 'Nyingineyo (Other Fine)'

    member = models.ForeignKey(Member, on_delete=models.CASCADE, related_name='fines')
    category = models.CharField(max_length=30, choices=Category.choices, default=Category.LATE_MEETING)
    amount = models.DecimalField(max_digits=10, decimal_places=2, default=Decimal('2000.00'), help_text="Amount in TZS")
    fine_date = models.DateField()
    
    is_paid = models.BooleanField(default=False)
    payment_date = models.DateField(null=True, blank=True)
    payment_method = models.CharField(max_length=20, choices=PaymentMethod.choices, default=PaymentMethod.CASH)
    reference_code = models.CharField(max_length=50, blank=True)
    
    issued_by = models.ForeignKey(Member, on_delete=models.SET_NULL, null=True, blank=True, related_name='fines_issued')
    notes = models.CharField(max_length=255, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-fine_date', '-created_at']
        verbose_name = 'Faini na Adhabu'
        verbose_name_plural = 'Faini na Adhabu (Fines & Penalties)'

    def __str__(self):
        status = 'Imelipwa' if self.is_paid else 'Haijalipwa'
        return f"{self.member.full_name} - {self.get_category_display()} (TZS {self.amount:,.0f} | {status})"


class WelfareClaim(models.Model):
    """
    Madai na Malipo ya Mfuko wa Jamii (Welfare Claims & Emergency Payouts):
    Disbursements from Mfuko wa Jamii for member emergencies (bereavement, sickness, childbirth).
    """
    class ClaimType(models.TextChoices):
        BEREAVEMENT = 'BEREAVEMENT', 'Msiba / Rambirambi (Bereavement)'
        SICKNESS = 'SICKNESS', 'Ugonjwa / Matibabu (Medical / Sickness)'
        CHILDBIRTH = 'CHILDBIRTH', 'Uzazi / Kujifungua (Childbirth)'
        DISASTER = 'DISASTER', 'Maafa / Ajali (Disaster / Emergency)'
        OTHER = 'OTHER', 'Nyingineyo (Other Welfare Aid)'

    class Status(models.TextChoices):
        PENDING = 'PENDING', 'Inasubiri Idhini (Pending Approval)'
        APPROVED = 'APPROVED', 'Imeidhinishwa (Approved)'
        DISBURSED = 'DISBURSED', 'Imelipwa (Disbursed)'
        REJECTED = 'REJECTED', 'Imekataliwa (Rejected)'

    member = models.ForeignKey(Member, on_delete=models.CASCADE, related_name='welfare_claims')
    claim_type = models.CharField(max_length=30, choices=ClaimType.choices, default=ClaimType.BEREAVEMENT)
    amount_requested = models.DecimalField(max_digits=12, decimal_places=2, help_text="Amount requested in TZS")
    amount_approved = models.DecimalField(max_digits=12, decimal_places=2, default=Decimal('0.00'), help_text="Approved TZS")
    status = models.CharField(max_length=20, choices=Status.choices, default=Status.PENDING)
    
    claim_date = models.DateField()
    disbursement_date = models.DateField(null=True, blank=True)
    payment_method = models.CharField(max_length=20, choices=PaymentMethod.choices, default=PaymentMethod.CASH)
    reference_code = models.CharField(max_length=50, blank=True)
    
    approved_by = models.ForeignKey(Member, on_delete=models.SET_NULL, null=True, blank=True, related_name='approved_claims')
    notes = models.TextField(blank=True, help_text="Maelezo ya tukio au sababu za uamuzi")
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-claim_date', '-created_at']
        verbose_name = 'Dai la Mfuko wa Jamii'
        verbose_name_plural = 'Madai ya Mfuko wa Jamii (Welfare Claims)'

    def __str__(self):
        return f"{self.member.full_name} - {self.get_claim_type_display()} (TZS {self.amount_requested:,.0f} | {self.get_status_display()})"


class VicobaCycle(models.Model):
    """
    Mzunguko wa Kikundi (Annual VICOBA Cycle & Share-Out / Kuvunja Kibubu):
    Standard VICOBA runs in yearly cycles (e.g. 52 weeks).
    Calculates total profits (Riba ya mikopo + Faini) and divides dividends (Gawio) per share.
    """
    name = models.CharField(max_length=100, help_text="e.g. Mzunguko wa 1 (2026/2027)")
    start_date = models.DateField()
    end_date = models.DateField()
    is_active = models.BooleanField(default=True, help_text="Kikao na michango inaendelea")
    is_closed = models.BooleanField(default=False, help_text="Kibubu kimeshavunjwa (Cycle completed)")
    
    share_unit_price = models.DecimalField(max_digits=10, decimal_places=2, default=Decimal('10000.00'), help_text="Thamani ya Hisa Moja")
    notes = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-start_date']
        verbose_name = 'Mzunguko wa VICOBA'
        verbose_name_plural = 'Mizunguko ya VICOBA (Cycles)'

    def __str__(self):
        status = 'Hai (Inaendelea)' if self.is_active else ('Imekamilika' if self.is_closed else 'Imefungwa')
        return f"{self.name} ({self.start_date.strftime('%b %Y')} - {self.end_date.strftime('%b %Y')}) [{status}]"

    def calculate_share_out(self):
        """
        Kuvunja Kibubu Engine:
        Total Capital = Total Shares
        Total Group Profit = Total Loan Interest Paid + Total Paid Fines
        Dividend per Share = Total Profit / Total Shares Count
        """
        from apps.savings.models import SharePurchase, FinePenalty
        from apps.loans.models import LoanRepayment, Loan

        total_shares_count = SharePurchase.objects.filter(
            purchase_date__gte=self.start_date,
            purchase_date__lte=self.end_date
        ).aggregate(total=models.Sum('shares_count'))['total'] or 0

        total_shares_amount = SharePurchase.objects.filter(
            purchase_date__gte=self.start_date,
            purchase_date__lte=self.end_date
        ).aggregate(total=models.Sum('total_amount'))['total'] or Decimal('0.00')

        # Total interest earned from loan repayments during cycle
        total_loan_interest_earned = Loan.objects.filter(
            disbursement_date__gte=self.start_date,
            disbursement_date__lte=self.end_date,
            status__in=[Loan.Status.DISBURSED, Loan.Status.COMPLETED]
        ).aggregate(total=models.Sum('interest_amount'))['total'] or Decimal('0.00')

        # Total collected fines
        total_fines_collected = FinePenalty.objects.filter(
            fine_date__gte=self.start_date,
            fine_date__lte=self.end_date,
            is_paid=True
        ).aggregate(total=models.Sum('amount'))['total'] or Decimal('0.00')

        # Total gross profit pool for sharing
        total_profit_pool = total_loan_interest_earned + total_fines_collected

        dividend_per_share = (total_profit_pool / Decimal(total_shares_count)) if total_shares_count > 0 else Decimal('0.00')
        payout_value_per_share = self.share_unit_price + dividend_per_share
        roi_percent = ((dividend_per_share / self.share_unit_price) * Decimal('100.00')) if self.share_unit_price > 0 else Decimal('0.00')

        return {
            'total_shares_count': total_shares_count,
            'total_shares_capital': total_shares_amount,
            'total_loan_interest': total_loan_interest_earned,
            'total_fines': total_fines_collected,
            'total_profit_pool': total_profit_pool,
            'dividend_per_share': dividend_per_share.quantize(Decimal('0.01')),
            'payout_value_per_share': payout_value_per_share.quantize(Decimal('0.01')),
            'roi_percent': roi_percent.quantize(Decimal('0.1')),
            'total_cycle_fund': (total_shares_amount + total_profit_pool).quantize(Decimal('0.01'))
        }
