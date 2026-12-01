import pandas as pd
import numpy as np
from decimal import Decimal
from django.db.models import Sum
from apps.members.models import Member
from apps.savings.models import SharePurchase, SavingsDeposit, SocialFundContribution
from apps.loans.models import Loan, LoanRepayment


class VicobaAnalyticsService:
    """
    Data Science & Financial Analytics Service for VICOBA / SACCOS.
    Provides credit scoring, portfolio risk, and dividend calculations.
    """

    @staticmethod
    def calculate_member_credit_score(member: Member) -> dict:
        """
        Calculates a data-driven creditworthiness score (0 - 100) for a member.
        Scoring parameters:
        1. Repayment Track Record (40 points)
        2. Share Capital Strength (30 points)
        3. Active Loan Burden Ratio (20 points)
        4. Membership Longevity (10 points)
        """
        score = 0.0

        # 1. Repayment Record (Max 40 points)
        loans = Loan.objects.filter(member=member)
        completed_loans = loans.filter(status=Loan.Status.COMPLETED).count()
        defaulted_loans = loans.filter(status=Loan.Status.DEFAULTED).count()
        active_loans = loans.filter(status=Loan.Status.DISBURSED).count()

        if loans.exists():
            if defaulted_loans > 0:
                repayment_score = max(0.0, 40.0 - (defaulted_loans * 20.0))
            else:
                repayment_score = 40.0 if completed_loans > 0 else 30.0
        else:
            repayment_score = 30.0  # Fresh borrower with no defaults
        score += repayment_score

        # 2. Share Capital Strength (Max 30 points)
        total_shares = SharePurchase.objects.filter(member=member).aggregate(
            total=Sum('shares_count')
        )['total'] or 0

        # Baseline: 50+ shares gets full 30 pts, otherwise proportional
        share_score = min(30.0, (total_shares / 50.0) * 30.0)
        score += share_score

        # 3. Active Debt to Savings Ratio (Max 20 points)
        total_shares_value = SharePurchase.objects.filter(member=member).aggregate(
            total=Sum('total_amount')
        )['total'] or Decimal('0.00')

        total_outstanding_debt = loans.filter(
            status__in=[Loan.Status.DISBURSED, Loan.Status.DEFAULTED]
        ).aggregate(total=Sum('remaining_balance'))['total'] or Decimal('0.00')

        if total_shares_value > 0:
            debt_ratio = float(total_outstanding_debt / total_shares_value)
            if debt_ratio == 0:
                debt_score = 20.0
            elif debt_ratio <= 1.0:
                debt_score = 15.0
            elif debt_ratio <= 2.0:
                debt_score = 10.0
            else:
                debt_score = 5.0
        else:
            debt_score = 5.0
        score += debt_score

        # 4. Membership Longevity (Max 10 points)
        days_active = (pd.Timestamp.now().date() - member.date_joined).days
        longevity_score = min(10.0, (days_active / 365.0) * 10.0)
        score += longevity_score

        final_score = round(score, 1)

        # Risk Classification
        if final_score >= 80:
            rating = "Low Risk (Excellent / Anakopesheka Sana)"
            badge_color = "success"
        elif final_score >= 60:
            rating = "Moderate Risk (Good / Anakopesheka)"
            badge_color = "primary"
        elif final_score >= 40:
            rating = "Fair Risk (Caution / Anahitaji Wadhamini Zaidi)"
            badge_color = "warning"
        else:
            rating = "High Risk (Critical / Hatari Kukopesha)"
            badge_color = "danger"

        return {
            "member_id": member.id,
            "member_number": member.member_number,
            "full_name": member.full_name,
            "credit_score": final_score,
            "rating": rating,
            "badge_color": badge_color,
            "total_shares": total_shares,
            "total_shares_value": float(total_shares_value),
            "total_outstanding_debt": float(total_outstanding_debt),
            "completed_loans": completed_loans,
            "defaulted_loans": defaulted_loans,
        }

    @staticmethod
    def get_group_portfolio_summary() -> dict:
        """
        Provides high-level financial summary for group executives:
        - Total Share Capital
        - Total Loans Disbursed
        - Total Interest Earned
        - Portfolio at Risk (PAR)
        """
        total_shares_value = SharePurchase.objects.aggregate(total=Sum('total_amount'))['total'] or Decimal('0.00')
        total_savings_value = SavingsDeposit.objects.aggregate(total=Sum('amount'))['total'] or Decimal('0.00')
        total_social_fund = SocialFundContribution.objects.aggregate(total=Sum('amount'))['total'] or Decimal('0.00')
        
        loans_disbursed = Loan.objects.aggregate(
            total_principal=Sum('principal_amount'),
            total_interest=Sum('interest_amount'),
            total_balance=Sum('remaining_balance')
        )

        total_principal = loans_disbursed['total_principal'] or Decimal('0.00')
        total_interest = loans_disbursed['total_interest'] or Decimal('0.00')
        outstanding_balance = loans_disbursed['total_balance'] or Decimal('0.00')

        defaulted_balance = Loan.objects.filter(status=Loan.Status.DEFAULTED).aggregate(
            total=Sum('remaining_balance')
        )['total'] or Decimal('0.00')

        # Portfolio at Risk (PAR %)
        par_percent = 0.0
        if outstanding_balance > 0:
            par_percent = round(float((defaulted_balance / outstanding_balance) * 100), 2)

        return {
            "total_share_capital": float(total_shares_value),
            "total_savings": float(total_savings_value),
            "total_social_fund": float(total_social_fund),
            "total_loans_disbursed": float(total_principal),
            "projected_interest_earnings": float(total_interest),
            "current_outstanding_balance": float(outstanding_balance),
            "portfolio_at_risk_percent": par_percent,
        }
