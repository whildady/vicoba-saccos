from django.contrib import admin
from .models import Loan, LoanGuarantor, LoanRepayment, MeetingSession, MeetingAttendance


class LoanGuarantorInline(admin.TabularInline):
    model = LoanGuarantor
    extra = 2


class LoanRepaymentInline(admin.TabularInline):
    model = LoanRepayment
    extra = 1
    readonly_fields = ('created_at',)


@admin.register(Loan)
class LoanAdmin(admin.ModelAdmin):
    list_display = (
        'loan_code', 
        'member', 
        'principal_amount', 
        'interest_rate_percent', 
        'total_payable', 
        'remaining_balance', 
        'status', 
        'due_date'
    )
    list_filter = ('status', 'duration_months', 'disbursement_date', 'due_date')
    search_fields = ('loan_code', 'member__member_number', 'member__first_name', 'member__last_name', 'purpose')
    readonly_fields = ('interest_amount', 'total_payable', 'remaining_balance', 'created_at', 'updated_at')
    inlines = [LoanGuarantorInline, LoanRepaymentInline]
    date_hierarchy = 'created_at'


@admin.register(LoanRepayment)
class LoanRepaymentAdmin(admin.ModelAdmin):
    list_display = ('loan', 'amount_paid', 'payment_date', 'payment_method', 'reference_code')
    list_filter = ('payment_date', 'payment_method')
    search_fields = ('loan__loan_code', 'loan__member__first_name', 'loan__member__last_name', 'reference_code')
    date_hierarchy = 'payment_date'


class MeetingAttendanceInline(admin.TabularInline):
    model = MeetingAttendance
    extra = 1


@admin.register(MeetingSession)
class MeetingSessionAdmin(admin.ModelAdmin):
    list_display = ('session_number', 'title', 'meeting_date', 'total_attendance', 'created_by')
    list_filter = ('meeting_date',)
    search_fields = ('title', 'agenda', 'minutes')
    inlines = [MeetingAttendanceInline]
    date_hierarchy = 'meeting_date'


@admin.register(MeetingAttendance)
class MeetingAttendanceAdmin(admin.ModelAdmin):
    list_display = ('session', 'member', 'status', 'created_at')
    list_filter = ('status', 'session__meeting_date')
    search_fields = ('member__first_name', 'member__last_name', 'member__member_number', 'session__title')

