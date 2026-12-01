from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db.models import Sum, Q
from decimal import Decimal
from datetime import date
from apps.members.models import Member
from .models import SharePurchase, SavingsDeposit, SocialFundContribution, PaymentMethod, FinePenalty, WelfareClaim, VicobaCycle
from apps.loans.models import Loan, LoanRepayment


@login_required(login_url='/login/')
def treasury_portal_view(request):
    """
    Dedicated Treasury Portal for Mweka Hazina (Treasurer):
    Strictly protected: Accessible only by Mweka Hazina (Treasurer) or Mwenyekiti (Chairperson/Admin).
    """
    user = request.user
    profile = getattr(user, 'vicoba_profile', None)
    is_treasurer = profile and profile.role == Member.Role.TREASURER
    is_chairperson = user.is_superuser or (profile and profile.role == Member.Role.CHAIRPERSON)

    if not (is_treasurer or is_chairperson):
        messages.error(request, "🚫 ZUIO LA USALAMA: Huna mamlaka ya kuingia kwenye Lango la Mweka Hazina (Treasury).")
        return redirect('members:my_account')

    # Check POST actions
    if request.method == 'POST':
        action = request.POST.get('action')

        try:
            # 1. Record Share Purchase
            if action == 'record_shares':
                member_id = request.POST.get('member_id')
                shares_count = int(request.POST.get('shares_count', '1'))
                unit_price = Decimal(request.POST.get('unit_price', '10000.00'))
                payment_method = request.POST.get('payment_method', PaymentMethod.MPESA)
                ref_code = request.POST.get('reference_code', '').strip()

                member = get_object_or_404(Member, id=member_id)
                SharePurchase.objects.create(
                    member=member,
                    shares_count=shares_count,
                    unit_price=unit_price,
                    purchase_date=date.today(),
                    payment_method=payment_method,
                    reference_code=ref_code
                )
                from apps.members.services import notify_member
                notify_member(
                    member,
                    title=f"🪙 Hisa Mpya Zimeingizwa ({shares_count} Hisa)",
                    message=f"Mweka Hazina amerekodi ununuzi wako wa hisa {shares_count} za thamani ya TZS {shares_count * unit_price:,.0f}. Salio lako la hisa na uwezo wa kukopa vimeongezeka!",
                    notification_type="success",
                    icon="fa-coins",
                    link="/members/my-shares/"
                )
                messages.success(request, f"Hisa {shares_count} (TZS {shares_count * unit_price:,.0f}) zimerekodiwa kwa mafanikio kwa {member.full_name}!")
                return redirect('savings:treasury_portal')

            # 2. Record Savings Deposit
            elif action == 'record_savings':
                member_id = request.POST.get('member_id')
                amount = Decimal(request.POST.get('amount', '0'))
                savings_type = request.POST.get('savings_type', SavingsDeposit.SavingsType.MANDATORY)
                payment_method = request.POST.get('payment_method', PaymentMethod.MPESA)
                ref_code = request.POST.get('reference_code', '').strip()

                member = get_object_or_404(Member, id=member_id)
                SavingsDeposit.objects.create(
                    member=member,
                    amount=amount,
                    savings_type=savings_type,
                    deposit_date=date.today(),
                    payment_method=payment_method,
                    reference_code=ref_code
                )
                from apps.members.services import notify_member
                notify_member(
                    member,
                    title=f"💰 Akiba Yako Imepokelewa (TZS {amount:,.0f})",
                    message=f"Akiba ya TZS {amount:,.0f} ({savings_type}) imepokelewa na kuwekwa kwenye akaunti yako na Mweka Hazina.",
                    notification_type="success",
                    icon="fa-piggy-bank",
                    link="/members/my-savings/"
                )
                messages.success(request, f"Akiba ya TZS {amount:,.0f} imerekodiwa kwa mafanikio kwa {member.full_name}!")
                return redirect('savings:treasury_portal')

            # 3. Record Loan Repayment
            elif action == 'record_repayment':
                loan_id = request.POST.get('loan_id')
                amount = Decimal(request.POST.get('amount', '0'))
                payment_method = request.POST.get('payment_method', PaymentMethod.MPESA)
                ref_code = request.POST.get('reference_code', '').strip()

                loan = get_object_or_404(Loan, id=loan_id)
                LoanRepayment.objects.create(
                    loan=loan,
                    amount_paid=amount,
                    payment_date=date.today(),
                    payment_method=payment_method,
                    reference_code=ref_code
                )
                from apps.members.services import notify_member
                notify_member(
                    loan.member,
                    title=f"🧾 Rejesho Limepokelewa (TZS {amount:,.0f})",
                    message=f"Rejesho lako la TZS {amount:,.0f} kwenye mkopo {loan.loan_code} limethibitishwa. Baki yako ya deni sasa ni TZS {loan.remaining_balance:,.0f}.",
                    notification_type="success",
                    icon="fa-money-bill-transfer",
                    link="/members/my-loans/"
                )
                messages.success(request, f"Rejesho la TZS {amount:,.0f} limerekodiwa kwa mkopo {loan.loan_code}. Salio jipya: TZS {loan.remaining_balance:,.0f}!")
                return redirect('savings:treasury_portal')

            # 4. Record Social Fund Contribution
            elif action == 'record_social_fund':
                member_id = request.POST.get('member_id')
                amount = Decimal(request.POST.get('amount', '2000.00'))
                payment_method = request.POST.get('payment_method', PaymentMethod.CASH)
                ref_code = request.POST.get('reference_code', '').strip()

                member = get_object_or_404(Member, id=member_id)
                SocialFundContribution.objects.create(
                    member=member,
                    amount=amount,
                    contribution_date=date.today(),
                    payment_method=payment_method,
                    reference_code=ref_code
                )
                from apps.members.services import notify_member
                notify_member(
                    member,
                    title="🛡️ Mchango wa Mfuko wa Jamii Umepokelewa",
                    message=f"Mchango wako wa Mfuko wa Jamii wa TZS {amount:,.0f} umepokelewa na Mweka Hazina.",
                    notification_type="success",
                    icon="fa-shield-heart",
                    link="/members/my-account/"
                )
                messages.success(request, f"Mchango wa Mfuko wa Jamii (TZS {amount:,.0f}) umerekodiwa kwa {member.full_name}!")
                return redirect('savings:treasury_portal')

            # 5. Record / Issue Fine (Faini na Adhabu)
            elif action == 'record_fine':
                member_id = request.POST.get('member_id')
                category = request.POST.get('category', FinePenalty.Category.LATE_MEETING)
                amount = Decimal(request.POST.get('amount', '2000.00'))
                notes = request.POST.get('notes', '').strip()
                member = get_object_or_404(Member, id=member_id)
                fine_obj = FinePenalty.objects.create(
                    member=member,
                    category=category,
                    amount=amount,
                    fine_date=date.today(),
                    issued_by=profile,
                    notes=notes
                )
                from apps.members.services import notify_member
                notify_member(
                    member,
                    title=f"⚠️ Umetozwa Faini ya VICOBA",
                    message=f"Umetozwa faini ya TZS {amount:,.0f} ({fine_obj.get_category_display()}). Sababu: {notes or fine_obj.get_category_display()}. Tafadhali wasilisha malipo Hazina.",
                    notification_type="danger",
                    icon="fa-gavel",
                    link="/members/my-account/"
                )
                messages.warning(request, f"Faini ya TZS {amount:,.0f} imetozwa kwa {member.full_name} ({category})!")
                return redirect('savings:treasury_portal')

            # 6. Pay Fine (Pokea Malipo ya Faini)
            elif action == 'pay_fine':
                fine_id = request.POST.get('fine_id')
                payment_method = request.POST.get('payment_method', PaymentMethod.CASH)
                ref_code = request.POST.get('reference_code', '').strip()
                fine = get_object_or_404(FinePenalty, id=fine_id)
                fine.is_paid = True
                fine.payment_date = date.today()
                fine.payment_method = payment_method
                fine.reference_code = ref_code
                fine.save()
                from apps.members.services import notify_member
                notify_member(
                    fine.member,
                    title="✅ Malipo ya Faini Yamethibitishwa",
                    message=f"Malipo ya faini yako ya TZS {fine.amount:,.0f} ({fine.get_category_display()}) yamepokelewa na kuthibitishwa na Mweka Hazina.",
                    notification_type="success",
                    icon="fa-receipt",
                    link="/members/my-account/"
                )
                messages.success(request, f"Malipo ya Faini TZS {fine.amount:,.0f} ya {fine.member.full_name} yamepokelewa kikamilifu!")
                return redirect('savings:treasury_portal')

            # 7. Disburse Welfare / Social Claim (Toa Malipo ya Mfuko wa Jamii)
            elif action == 'disburse_welfare':
                claim_id = request.POST.get('claim_id')
                amount_approved = Decimal(request.POST.get('amount_approved', '0'))
                payment_method = request.POST.get('payment_method', PaymentMethod.CASH)
                ref_code = request.POST.get('reference_code', '').strip()
                claim = get_object_or_404(WelfareClaim, id=claim_id)
                claim.amount_approved = amount_approved if amount_approved > 0 else claim.amount_requested
                claim.status = WelfareClaim.Status.DISBURSED
                claim.disbursement_date = date.today()
                claim.payment_method = payment_method
                claim.reference_code = ref_code
                claim.approved_by = profile
                claim.save()
                from apps.members.services import notify_member
                notify_member(
                    claim.member,
                    title="🛡️ Msaada wa Mfuko wa Jamii Umetolewa",
                    message=f"Msaada wako wa Mfuko wa Jamii wa TZS {claim.amount_approved:,.0f} ({claim.get_claim_type_display()}) umetolewa rasmi na Mweka Hazina.",
                    notification_type="success",
                    icon="fa-hand-holding-heart",
                    link="/members/my-account/"
                )
                messages.success(request, f"Msaada wa Mfuko wa Jamii wa TZS {claim.amount_approved:,.0f} umetolewa kwa {claim.member.full_name}!")
                return redirect('savings:treasury_portal')

            # 8. Delete / Reverse Erroneous Transaction (CRUD - Delete)
            elif action == 'delete_transaction':
                trans_type = request.POST.get('trans_type')
                trans_id = request.POST.get('trans_id')
                if trans_type == 'repayment':
                    rep = get_object_or_404(LoanRepayment, id=trans_id)
                    amt = rep.amount_paid
                    code = rep.loan.loan_code
                    rep.delete()
                    messages.warning(request, f"Rejesho la TZS {amt:,.0f} kwenye mkopo {code} limefutwa.")
                elif trans_type == 'share':
                    sh = get_object_or_404(SharePurchase, id=trans_id)
                    cnt = sh.shares_count
                    name = sh.member.full_name
                    sh.delete()
                    messages.warning(request, f"Muamala wa Hisa {cnt} za {name} umefutwa.")
                elif trans_type == 'savings':
                    sv = get_object_or_404(SavingsDeposit, id=trans_id)
                    amt = sv.amount
                    name = sv.member.full_name
                    sv.delete()
                    messages.warning(request, f"Akiba ya TZS {amt:,.0f} ya {name} imefutwa.")
                return redirect('savings:treasury_portal')

        except Exception as e:
            messages.error(request, f"Hitilafu wakati wa kurekodi muamala: {e}")

    # Aggregates for Treasury Dashboard
    total_shares = SharePurchase.objects.aggregate(total=Sum('total_amount'))['total'] or Decimal('0.00')
    total_savings = SavingsDeposit.objects.aggregate(total=Sum('amount'))['total'] or Decimal('0.00')
    total_social = SocialFundContribution.objects.aggregate(total=Sum('amount'))['total'] or Decimal('0.00')
    total_repayments = LoanRepayment.objects.aggregate(total=Sum('amount_paid'))['total'] or Decimal('0.00')

    # Active loans with remaining balance
    active_loans = Loan.objects.filter(remaining_balance__gt=Decimal('0.00')).select_related('member')

    # All active members for selection
    members = Member.objects.filter(status=Member.Status.ACTIVE)

    # Recent transactions lists
    recent_shares = SharePurchase.objects.select_related('member')[:10]
    recent_savings = SavingsDeposit.objects.select_related('member')[:10]
    recent_repayments = LoanRepayment.objects.select_related('loan', 'loan__member')[:10]
    recent_social = SocialFundContribution.objects.select_related('member')[:10]

    # Fines & Welfare Aggregates
    total_fines_collected = FinePenalty.objects.filter(is_paid=True).aggregate(t=Sum('amount'))['t'] or Decimal('0.00')
    total_fines_pending = FinePenalty.objects.filter(is_paid=False).aggregate(t=Sum('amount'))['t'] or Decimal('0.00')
    total_welfare_disbursed = WelfareClaim.objects.filter(status=WelfareClaim.Status.DISBURSED).aggregate(t=Sum('amount_approved'))['t'] or Decimal('0.00')
    net_social_fund = max(Decimal('0.00'), total_social - total_welfare_disbursed)

    recent_fines = FinePenalty.objects.select_related('member')[:10]
    recent_welfare = WelfareClaim.objects.select_related('member')[:10]

    # Active Annual Cycle & Share-Out (Kuvunja Kibubu)
    active_cycle = VicobaCycle.objects.filter(is_active=True).first()
    cycle_share_out = active_cycle.calculate_share_out() if active_cycle else None

    # === NOTIFICATION SYSTEM for Mweka Hazina ===
    notifications = []
    pending_repayments = Loan.objects.filter(remaining_balance__gt=Decimal('0.00')).count()
    if pending_repayments > 0:
        notifications.append({
            'type': 'info',
            'icon': 'fa-coins',
            'msg': f'Mikopo {pending_repayments} iko hai — fuatilia marejesho na hali ya deni.'
        })
    if total_fines_pending > Decimal('0.00'):
        notifications.append({
            'type': 'warning',
            'icon': 'fa-gavel',
            'msg': f'Kuna faini za TZS {total_fines_pending:,.0f} ambazo hazijalipwa na wanachama.'
        })

    context = {
        'total_shares': total_shares,
        'total_savings': total_savings,
        'total_social': total_social,
        'net_social_fund': net_social_fund,
        'total_welfare_disbursed': total_welfare_disbursed,
        'total_fines_collected': total_fines_collected,
        'total_fines_pending': total_fines_pending,
        'total_repayments': total_repayments,
        'total_liquidity': total_shares + total_savings + total_repayments + net_social_fund + total_fines_collected,
        'active_loans': active_loans,
        'members': members,
        'recent_shares': recent_shares,
        'recent_savings': recent_savings,
        'recent_repayments': recent_repayments,
        'recent_social': recent_social,
        'recent_fines': recent_fines,
        'recent_welfare': recent_welfare,
        'active_cycle': active_cycle,
        'cycle_share_out': cycle_share_out,
        'active_tab': 'treasury',
        'portal_alerts': notifications,
    }
    return render(request, 'savings/treasury_portal.html', context)


@login_required(login_url='/login/')
def shares_ledger_view(request):
    """
    Dedicated Shares Register (Daftari la Hisa) Page for Mweka Hazina.
    Full ledger of all share transactions, purchase recording, and SweetAlert2 deletion.
    """
    if request.method == 'POST':
        action = request.POST.get('action')
        try:
            if action == 'record_shares':
                member_id = request.POST.get('member_id')
                shares_count = int(request.POST.get('shares_count', '1'))
                unit_price = Decimal(request.POST.get('unit_price', '10000.00'))
                payment_method = request.POST.get('payment_method', PaymentMethod.MPESA)
                ref_code = request.POST.get('reference_code', '').strip()

                member = get_object_or_404(Member, id=member_id)
                SharePurchase.objects.create(
                    member=member,
                    shares_count=shares_count,
                    unit_price=unit_price,
                    purchase_date=date.today(),
                    payment_method=payment_method,
                    reference_code=ref_code
                )
                messages.success(request, f"Hisa {shares_count} za {member.full_name} zimerekodiwa!")
                return redirect('savings:shares_ledger')

            elif action == 'delete_transaction':
                trans_id = request.POST.get('trans_id')
                sh = get_object_or_404(SharePurchase, id=trans_id)
                cnt = sh.shares_count
                name = sh.member.full_name
                sh.delete()
                messages.warning(request, f"Hisa {cnt} za {name} zimefutwa.")
                return redirect('savings:shares_ledger')
        except Exception as e:
            messages.error(request, f"Hitilafu: {e}")

    query = (request.GET.get('search') or request.GET.get('q') or '').strip()
    shares_qs = SharePurchase.objects.select_related('member').order_by('-purchase_date')
    if query:
        shares_qs = shares_qs.filter(
            Q(reference_code__icontains=query) |
            Q(member__first_name__icontains=query) |
            Q(member__last_name__icontains=query) |
            Q(member__member_number__icontains=query)
        )
    total_shares_count = shares_qs.aggregate(total=Sum('shares_count'))['total'] or 0
    total_shares_val = shares_qs.aggregate(total=Sum('total_amount'))['total'] or Decimal('0.00')
    members = Member.objects.filter(status=Member.Status.ACTIVE)

    context = {
        'shares_list': shares_qs,
        'total_shares_count': total_shares_count,
        'total_shares_val': total_shares_val,
        'members': members,
        'active_tab': 'shares_ledger',
    }
    return render(request, 'savings/shares_ledger.html', context)


@login_required(login_url='/login/')
def savings_ledger_view(request):
    """
    Dedicated Savings Ledger (Akiba za Wanachama) Page for Mweka Hazina.
    Full ledger of mandatory & voluntary savings deposits, recording modal, and SweetAlert2 deletion.
    """
    if request.method == 'POST':
        action = request.POST.get('action')
        try:
            if action == 'record_savings':
                member_id = request.POST.get('member_id')
                amount = Decimal(request.POST.get('amount', '0'))
                savings_type = request.POST.get('savings_type', SavingsDeposit.SavingsType.MANDATORY)
                payment_method = request.POST.get('payment_method', PaymentMethod.MPESA)
                ref_code = request.POST.get('reference_code', '').strip()

                member = get_object_or_404(Member, id=member_id)
                SavingsDeposit.objects.create(
                    member=member,
                    amount=amount,
                    savings_type=savings_type,
                    deposit_date=date.today(),
                    payment_method=payment_method,
                    reference_code=ref_code
                )
                messages.success(request, f"Akiba ya TZS {amount:,.0f} ya {member.full_name} imerekodiwa!")
                return redirect('savings:savings_ledger')

            elif action == 'delete_transaction':
                trans_id = request.POST.get('trans_id')
                sv = get_object_or_404(SavingsDeposit, id=trans_id)
                amt = sv.amount
                name = sv.member.full_name
                sv.delete()
                messages.warning(request, f"Akiba ya TZS {amt:,.0f} ya {name} imefutwa.")
                return redirect('savings:savings_ledger')
        except Exception as e:
            messages.error(request, f"Hitilafu: {e}")

    savings_qs = SavingsDeposit.objects.select_related('member').order_by('-deposit_date')
    total_savings_val = savings_qs.aggregate(total=Sum('amount'))['total'] or Decimal('0.00')
    members = Member.objects.filter(status=Member.Status.ACTIVE)

    context = {
        'savings_list': savings_qs,
        'total_savings_val': total_savings_val,
        'members': members,
        'active_tab': 'savings_ledger',
    }
    return render(request, 'savings/savings_ledger.html', context)


@login_required(login_url='/login/')
def repayments_ledger_view(request):
    """
    Dedicated Loan Repayments (Marejesho ya Mikopo) Page for Mweka Hazina.
    Full ledger of repayments, remaining debt balances, recording modal, and SweetAlert2 deletion.
    """
    if request.method == 'POST':
        action = request.POST.get('action')
        try:
            if action == 'record_repayment':
                loan_id = request.POST.get('loan_id')
                amount = Decimal(request.POST.get('amount', '0'))
                payment_method = request.POST.get('payment_method', PaymentMethod.MPESA)
                ref_code = request.POST.get('reference_code', '').strip()

                loan = get_object_or_404(Loan, id=loan_id)
                LoanRepayment.objects.create(
                    loan=loan,
                    amount_paid=amount,
                    payment_date=date.today(),
                    payment_method=payment_method,
                    reference_code=ref_code
                )
                messages.success(request, f"Rejesho la TZS {amount:,.0f} kwa mkopo {loan.loan_code} limerekodiwa!")
                return redirect('savings:repayments_ledger')

            elif action == 'delete_transaction':
                trans_id = request.POST.get('trans_id')
                rp = get_object_or_404(LoanRepayment, id=trans_id)
                amt = rp.amount_paid
                loan_c = rp.loan.loan_code
                rp.delete()
                messages.warning(request, f"Rejesho la TZS {amt:,.0f} kwa mkopo {loan_c} limefutwa.")
                return redirect('savings:repayments_ledger')
        except Exception as e:
            messages.error(request, f"Hitilafu: {e}")

    query = (request.GET.get('search') or request.GET.get('q') or '').strip()
    repayments_qs = LoanRepayment.objects.select_related('loan', 'loan__member').order_by('-payment_date')
    if query:
        repayments_qs = repayments_qs.filter(
            Q(reference_code__icontains=query) |
            Q(loan__loan_code__icontains=query) |
            Q(loan__member__first_name__icontains=query) |
            Q(loan__member__last_name__icontains=query) |
            Q(loan__member__member_number__icontains=query)
        )
    total_repayments = repayments_qs.aggregate(total=Sum('amount_paid'))['total'] or Decimal('0.00')
    active_loans = Loan.objects.filter(remaining_balance__gt=Decimal('0.00')).select_related('member')

    context = {
        'repayments_list': repayments_qs,
        'total_repayments': total_repayments,
        'active_loans': active_loans,
        'active_tab': 'repayments_ledger',
    }
    return render(request, 'savings/repayments_ledger.html', context)
