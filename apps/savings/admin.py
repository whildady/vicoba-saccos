from django.contrib import admin
from .models import SharePurchase, SavingsDeposit, SocialFundContribution, FinePenalty, WelfareClaim, VicobaCycle


@admin.register(SharePurchase)
class SharePurchaseAdmin(admin.ModelAdmin):
    list_display = ('member', 'shares_count', 'unit_price', 'total_amount', 'purchase_date', 'payment_method', 'reference_code')
    list_filter = ('purchase_date', 'payment_method')
    search_fields = ('member__member_number', 'member__first_name', 'member__last_name', 'reference_code')
    date_hierarchy = 'purchase_date'


@admin.register(SavingsDeposit)
class SavingsDepositAdmin(admin.ModelAdmin):
    list_display = ('member', 'amount', 'savings_type', 'deposit_date', 'payment_method', 'reference_code')
    list_filter = ('savings_type', 'deposit_date', 'payment_method')
    search_fields = ('member__member_number', 'member__first_name', 'member__last_name', 'reference_code')
    date_hierarchy = 'deposit_date'


@admin.register(SocialFundContribution)
class SocialFundContributionAdmin(admin.ModelAdmin):
    list_display = ('member', 'amount', 'contribution_date', 'payment_method', 'reference_code')
    list_filter = ('contribution_date', 'payment_method')
    search_fields = ('member__member_number', 'member__first_name', 'member__last_name', 'reference_code')
    date_hierarchy = 'contribution_date'


@admin.register(FinePenalty)
class FinePenaltyAdmin(admin.ModelAdmin):
    list_display = ('member', 'category', 'amount', 'fine_date', 'is_paid', 'payment_date', 'issued_by')
    list_filter = ('is_paid', 'category', 'fine_date')
    search_fields = ('member__first_name', 'member__last_name', 'member__member_number', 'notes')
    date_hierarchy = 'fine_date'


@admin.register(WelfareClaim)
class WelfareClaimAdmin(admin.ModelAdmin):
    list_display = ('member', 'claim_type', 'amount_requested', 'amount_approved', 'status', 'claim_date', 'disbursement_date')
    list_filter = ('status', 'claim_type', 'claim_date')
    search_fields = ('member__first_name', 'member__last_name', 'member__member_number', 'notes')
    date_hierarchy = 'claim_date'


@admin.register(VicobaCycle)
class VicobaCycleAdmin(admin.ModelAdmin):
    list_display = ('name', 'start_date', 'end_date', 'is_active', 'is_closed', 'share_unit_price')
    list_filter = ('is_active', 'is_closed')
    search_fields = ('name', 'notes')

