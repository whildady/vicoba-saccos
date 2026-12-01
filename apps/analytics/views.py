from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.http import HttpResponse, JsonResponse
from django.urls import reverse
from django.db.models import Q
from django.contrib import messages
from django.contrib.auth.models import User
from datetime import date
from django.utils import timezone
from decimal import Decimal
from apps.members.models import Member, SupportTicket, SystemNotification
from apps.members.services import get_next_member_number
from apps.loans.models import Loan, LoanGuarantor, LoanRepayment
from apps.savings.models import SharePurchase, SavingsDeposit, SocialFundContribution, PaymentMethod
from .services import VicobaAnalyticsService
import pandas as pd
import io


@login_required(login_url='/login/')
def dashboard_view(request):
    """
    Main Executive & Financial Intelligence Dashboard for VICOBA / SACCOS.
    Accessible only by Chairperson / Admin. Other actors are routed to their designated portals.
    """
    user = request.user
    profile = getattr(user, 'vicoba_profile', None)
    is_chairperson = user.is_superuser or (profile and profile.role == Member.Role.CHAIRPERSON)

    if not is_chairperson:
        if profile and profile.role == Member.Role.SECRETARY:
            return redirect('loans:secretary_portal')
        elif profile and profile.role == Member.Role.TREASURER:
            return redirect('savings:treasury_portal')
        else:
            return redirect('members:my_account')

    if request.method == 'POST':
        action = request.POST.get('action')

        if action == 'add_member':
            first_name = request.POST.get('first_name', '').strip()
            last_name = request.POST.get('last_name', '').strip()
            phone_number = request.POST.get('phone_number', '').strip()
            national_id = request.POST.get('national_id', '').strip()
            role = request.POST.get('role', Member.Role.MEMBER).strip()
            username = request.POST.get('username', '').strip()
            password = request.POST.get('password', '').strip() or 'vicoba123'
            initial_shares = int(request.POST.get('initial_shares', '0') or '0')

            if not first_name or not last_name:
                messages.error(request, "Tafadhali jaza jina la kwanza na jina la ukoo.")
                return redirect('analytics:dashboard')

            member_number = get_next_member_number("VCB")

            if not username:
                username = f"{first_name.lower()}{Member.objects.count() + 1}"

            # Create User if username doesn't exist
            if User.objects.filter(username=username).exists():
                username = f"{first_name.lower()}_{Member.objects.count() + 1}_{date.today().strftime('%d%m')}"

            user = User.objects.create_user(
                username=username,
                password=password,
                first_name=first_name,
                last_name=last_name,
                is_staff=(role in [Member.Role.CHAIRPERSON, Member.Role.TREASURER, Member.Role.SECRETARY]),
                is_superuser=(role == Member.Role.CHAIRPERSON)
            )

            member = Member.objects.create(
                user=user,
                member_number=member_number,
                first_name=first_name,
                last_name=last_name,
                phone_number=phone_number or "+255700000000",
                national_id_nida=national_id,
                role=role if role in Member.Role.values else Member.Role.MEMBER,
                status=Member.Status.ACTIVE,
                date_joined=date.today()
            )

            # Record initial shares if entered
            if initial_shares > 0:
                SharePurchase.objects.create(
                    member=member,
                    shares_count=initial_shares,
                    unit_price=Decimal('10000.00'),
                    payment_method=PaymentMethod.CASH,
                    purchase_date=date.today(),
                    notes="Hisa za mwanzo za usajili"
                )

            messages.success(
                request,
                f"Hongera! Mwanachama {member.full_name} ({member_number}) amesajiliwa kikamilifu. "
                f"Jina la kuingilia (Username): '{username}' | Password: '{password}'."
            )
            return redirect('analytics:dashboard')

        elif action in ['edit_member', 'change_role']:
            member_id = request.POST.get('member_id')
            member = get_object_or_404(Member, id=member_id)
            old_role = member.role
            old_role_display = member.get_role_display()

            if action == 'edit_member':
                member.first_name = request.POST.get('first_name', member.first_name).strip()
                member.last_name = request.POST.get('last_name', member.last_name).strip()
                member.phone_number = request.POST.get('phone_number', member.phone_number).strip()
                member.national_id_nida = request.POST.get('national_id', member.national_id_nida).strip()
                new_status = request.POST.get('status', member.status).strip()
                if new_status in Member.Status.values:
                    member.status = new_status

            new_role = request.POST.get('role', member.role).strip()
            if new_role in Member.Role.values:
                member.role = new_role
            member.save()

            if member.user:
                if action == 'edit_member':
                    member.user.first_name = member.first_name
                    member.user.last_name = member.last_name
                member.user.is_staff = (member.role in [Member.Role.CHAIRPERSON, Member.Role.TREASURER, Member.Role.SECRETARY])
                member.user.is_superuser = (member.role == Member.Role.CHAIRPERSON)
                member.user.save()

                if new_role != old_role:
                    from apps.members.models import SystemNotification
                    link = '/members/my-account/'
                    icon = 'fa-user'
                    ntype = 'info'
                    if new_role == Member.Role.TREASURER:
                        link = '/treasury/'
                        icon = 'fa-vault'
                        ntype = 'success'
                        title = "🎉 Uteuzi wa Wadhifa: Mweka Hazina (Treasurer)"
                        msg = f"Hongera sana {member.first_name}! Mwenyekiti amekuteua rasmi kuwa Mweka Hazina. Akaunti yako imesasishwa na sasa una mamlaka ya kusimamia Hazina."
                    elif new_role == Member.Role.SECRETARY:
                        link = '/secretary/'
                        icon = 'fa-pen-nib'
                        ntype = 'info'
                        title = "📋 Uteuzi wa Wadhifa: Katibu (Secretary)"
                        msg = f"Hongera sana {member.first_name}! Mwenyekiti amekuteua rasmi kuwa Katibu. Akaunti yako imesasishwa na sasa una mamlaka ya kusimamia Sekretarieti."
                    elif new_role == Member.Role.CHAIRPERSON:
                        link = '/'
                        icon = 'fa-crown'
                        ntype = 'warning'
                        title = "👑 Uongozi Mkuu: Mwenyekiti"
                        msg = f"Hongera sana {member.first_name}! Wadhifa wako umesasishwa kuwa Mwenyekiti."
                    else:
                        title = "Taarifa ya Wadhifa"
                        msg = f"Wadhifa wako sasa ni Mwanachama wa Kawaida kutoka {old_role_display}."

                    SystemNotification.objects.create(
                        user=member.user,
                        title=title,
                        message=msg,
                        notification_type=ntype,
                        icon=icon,
                        link=link
                    )

            if action == 'change_role':
                messages.success(request, f"Wadhifa wa {member.full_name} ({member.member_number}) umebadilishwa kuwa {member.get_role_display()} kikamilifu!")
            else:
                messages.success(request, f"Taarifa za mwanachama {member.full_name} ({member.member_number}) zimesasishwa kikamilifu!")
            return redirect('analytics:dashboard')

        elif action == 'delete_member':
            member_id = request.POST.get('member_id')
            member = get_object_or_404(Member, id=member_id)

            # SECURITY ENFORCEMENT: Non-admins cannot delete Chairperson!
            is_target_chairperson = (member.role == Member.Role.CHAIRPERSON) or (member.user and member.user.is_superuser)
            current_actor = getattr(request.user, 'vicoba_profile', None)
            is_current_admin = request.user.is_superuser or (current_actor and current_actor.role == Member.Role.CHAIRPERSON)
            admin_key = request.POST.get('admin_key', '').strip()

            if is_target_chairperson:
                if not is_current_admin:
                    messages.error(request, "🚫 ZUIO KIKUU LA USALAMA: Huwezi kumfuta Mwenyekiti/Msimamizi Mkuu! Viongozi wengine hawana mamlaka ya kumfuta Mwenyekiti.")
                    return redirect('analytics:dashboard')
                if admin_key != 'KOBAFLOW-ADMIN-2026':
                    messages.error(request, "🚫 ZUIO LA USALAMA: Kufuta akaunti ya Mwenyekiti/Admin mwingine kunahitaji Admin Master Key (KOBAFLOW-ADMIN-2026)!")
                    return redirect('analytics:dashboard')

            name = member.full_name
            num = member.member_number
            user_obj = member.user
            member.delete()
            if user_obj:
                user_obj.delete()
            messages.warning(request, f"Mwanachama {name} ({num}) amefutwa kikamilifu kwenye mfumo.")
            return redirect('analytics:dashboard')

    summary = VicobaAnalyticsService.get_group_portfolio_summary()
    members = Member.objects.filter(user__isnull=False).order_by('member_number')

    member_scores = []
    for member in members:
        score_data = VicobaAnalyticsService.calculate_member_credit_score(member)
        score_data['member'] = member
        # Find active loan if any
        score_data['active_loan'] = Loan.objects.filter(
            member=member,
            status=Loan.Status.DISBURSED
        ).first()
        # Accurate savings sum
        from django.db.models import Sum as DbSum
        savings_total = SavingsDeposit.objects.filter(member=member).aggregate(total=DbSum('amount'))['total'] or Decimal('0.00')
        score_data['total_savings'] = float(savings_total)
        member_scores.append(score_data)

    pending_loans_count = Loan.objects.filter(status=Loan.Status.PENDING).count()

    # === NOTIFICATION SYSTEM for Mwenyekiti ===
    notifications = []
    if pending_loans_count > 0:
        notifications.append({
            'type': 'warning',
            'icon': 'fa-clock',
            'msg': f'Kuna maombi {pending_loans_count} ya mikopo yanayosubiri idhini yako.'
        })
    inactive_members = members.filter(status='INACTIVE').count()
    if inactive_members > 0:
        notifications.append({
            'type': 'info',
            'icon': 'fa-user-xmark',
            'msg': f'Wanachama {inactive_members} wana akaunti zilizosimamishwa — kagua.'
        })

    current_actor = getattr(request.user, 'vicoba_profile', None)
    is_chairperson_or_admin = request.user.is_superuser or (current_actor and current_actor.role == Member.Role.CHAIRPERSON)

    context = {
        'summary': summary,
        'member_scores': member_scores,
        'total_members': members.count(),
        'pending_loans_count': pending_loans_count,
        'active_tab': 'dashboard',
        'portal_alerts': notifications,
        'is_chairperson_or_admin': is_chairperson_or_admin,
    }
    return render(request, 'analytics/dashboard.html', context)


def export_members_excel_view(request):
    """
    Data Science / Python Export: Generates a professional Excel report of all members
    and credit scores using Pandas and OpenPyXL.
    """
    members = Member.objects.filter(user__isnull=False).order_by('member_number')
    records = []
    for member in members:
        score = VicobaAnalyticsService.calculate_member_credit_score(member)
        records.append({
            "Member No": member.member_number,
            "Full Name": member.full_name,
            "Phone": member.phone_number,
            "Role": member.get_role_display(),
            "Total Shares": score['total_shares'],
            "Shares Value (TZS)": score['total_shares_value'],
            "Active Debt (TZS)": score['total_outstanding_debt'],
            "Credit Score (0-100)": score['credit_score'],
            "Risk Category": score['rating'],
        })

    df = pd.DataFrame(records)

    output = io.BytesIO()
    with pd.ExcelWriter(output, engine='openpyxl') as writer:
        df.to_excel(writer, index=False, sheet_name='VICOBA Members')
    
    output.seek(0)
    response = HttpResponse(
        output.getvalue(),
        content_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet'
    )
    response['Content-Disposition'] = 'attachment; filename="VICOBA_Member_Credit_Report.xlsx"'
    return response


def risk_assessment_view(request):
    """
    Dedicated Data Science Credit Risk Assessment Page for Chairperson / Admin.
    Powered by Pandas creditworthiness algorithm & historical repayment metrics.
    """
    members = Member.objects.filter(user__isnull=False).order_by('member_number')
    member_scores = []
    for m in members:
        score_data = VicobaAnalyticsService.calculate_member_credit_score(m)
        score_data['full_name'] = m.full_name
        score_data['member_number'] = m.member_number
        score_data['member_id'] = m.id
        score_data['member'] = m
        member_scores.append(score_data)

    context = {
        'member_scores': member_scores,
        'total_members': members.count(),
        'active_tab': 'risk_assessment',
    }
    return render(request, 'analytics/risk_assessment.html', context)


def reports_view(request):
    """
    Dedicated Professional Master Report Page for Previewing & Downloading.
    Provides an interactive preview of all members, shares, savings, and credit scores
    before the user clicks to download the official Excel spreadsheet.
    """
    members = Member.objects.filter(user__isnull=False).order_by('member_number')
    records = []
    total_shares_val = Decimal('0.00')
    total_debt_val = Decimal('0.00')
    total_shares_count = 0

    for m in members:
        score = VicobaAnalyticsService.calculate_member_credit_score(m)
        total_shares_val += Decimal(str(score['total_shares_value']))
        total_debt_val += Decimal(str(score['total_outstanding_debt']))
        total_shares_count += score['total_shares']
        records.append({
            'member': m,
            'member_number': m.member_number,
            'full_name': m.full_name,
            'phone': m.phone_number,
            'role': m.get_role_display(),
            'shares_count': score['total_shares'],
            'shares_value': Decimal(str(score['total_shares_value'])),
            'debt': Decimal(str(score['total_outstanding_debt'])),
            'credit_score': score['credit_score'],
            'rating': score['rating'],
            'badge_color': score['badge_color'],
        })

    avg_score = round(sum(r['credit_score'] for r in records) / len(records), 1) if records else 0

    context = {
        'records': records,
        'total_members': members.count(),
        'total_shares_val': total_shares_val,
        'total_debt_val': total_debt_val,
        'total_shares_count': total_shares_count,
        'avg_score': avg_score,
        'report_date': date.today(),
        'active_tab': 'reports',
    }
    return render(request, 'analytics/reports.html', context)


def system_admin_view(request):
    """
    Dedicated Modern System Administration & Governance Portal for Mwenyekiti.
    Fully integrated into KobaFlow layout (maintaining sidebar & header).
    Allows:
    - User accounts management (View all users, toggle active status, reset password, change staff status)
    - Database model audit & records statistics
    - System governance parameters (interest rate, share price, loan duration limit, borrowing multiplier)
    - Direct access to the console and database integrity inspection
    """
    if request.method == 'POST':
        action = request.POST.get('action')
        
        # 1. Toggle user active status
        if action == 'toggle_user_active':
            user_id = request.POST.get('user_id')
            target_user = get_object_or_404(User, id=user_id)
            if target_user.is_superuser and target_user == request.user:
                messages.warning(request, "Huwezi kusitisha akaunti yako mwenyewe ya Msimamizi Mkuu!")
            else:
                target_user.is_active = not target_user.is_active
                target_user.save()
                status_str = "Hai (Active)" if target_user.is_active else "Imezimwa (Inactive)"
                messages.success(request, f"Akaunti ya mtumiaji @{target_user.username} sasa ni {status_str}.")
            return redirect('analytics:system_admin')

        # 2. Reset user password
        elif action == 'reset_user_password':
            user_id = request.POST.get('user_id')
            new_pwd = request.POST.get('new_password', '').strip()
            target_user = get_object_or_404(User, id=user_id)
            if len(new_pwd) < 6:
                messages.error(request, "Nenosiri jipya lazima liwe na angalau tarakimu 6.")
            else:
                target_user.set_password(new_pwd)
                target_user.save()
                messages.success(request, f"Nenosiri la mtumiaji @{target_user.username} limewekwa upya kwa mafanikio!")
            return redirect('analytics:system_admin')

        # 3. Create new user account
        elif action == 'create_user_account':
            username = request.POST.get('username', '').strip()
            password = request.POST.get('password', '').strip()
            first_name = request.POST.get('first_name', '').strip()
            last_name = request.POST.get('last_name', '').strip()
            is_staff = bool(request.POST.get('is_staff'))
            
            if User.objects.filter(username=username).exists():
                messages.error(request, f"Jina la mtumiaji @{username} tayari limetumika.")
            elif len(password) < 6:
                messages.error(request, "Nenosiri lazima liwe na angalau tarakimu 6.")
            else:
                User.objects.create_user(
                    username=username,
                    password=password,
                    first_name=first_name,
                    last_name=last_name,
                    is_staff=is_staff
                )
                messages.success(request, f"Akaunti ya mtumiaji @{username} imeundwa kikamilifu!")
            return redirect('analytics:system_admin')

    users_list = User.objects.all().select_related('vicoba_profile').order_by('-date_joined')
    
    # Model statistics
    db_stats = {
        'members_count': Member.objects.count(),
        'active_members': Member.objects.filter(status=Member.Status.ACTIVE).count(),
        'loans_count': Loan.objects.count(),
        'active_loans': Loan.objects.filter(status=Loan.Status.DISBURSED).count(),
        'guarantors_count': LoanGuarantor.objects.count(),
        'shares_records': SharePurchase.objects.count(),
        'savings_records': SavingsDeposit.objects.count(),
        'repayments_records': LoanRepayment.objects.count(),
        'social_records': SocialFundContribution.objects.count(),
        'users_count': users_list.count(),
    }

    context = {
        'users_list': users_list,
        'db_stats': db_stats,
        'active_tab': 'system_admin',
    }
    return render(request, 'analytics/system_admin.html', context)


def global_search_view(request):
    """
    Universal System Search Engine (Spotlight Omnisearch):
    Searches across:
    - Wanachama (Members by name, phone, member number, NIDA)
    - Mikopo (Loans by code, purpose, borrower name, status)
    - Miamala ya Fedha (Shares, Savings, Repayments by ref code or member)
    - Kurasa za Mfumo & Njia za Mkato (Navigation Pages & Features)
    Returns JSON response for asynchronous search UI.
    """
    query = request.GET.get('q', '').strip()
    category = request.GET.get('cat', 'all').strip()

    # Pre-defined system pages navigation index
    system_pages = [
        {
            'category': 'Kurasa & Huduma',
            'title': 'Muhtasari Mkuu wa Mfumo',
            'subtitle': 'Dashibodi kuu, chati za hisa, mikopo na uwekezaji',
            'url': reverse('analytics:dashboard'),
            'icon': 'fa-solid fa-chart-pie',
            'badge': 'Dashibodi',
            'keywords': ['muhtasari', 'dashboard', 'analytics', 'chati', 'home', 'nyumbani']
        },
        {
            'category': 'Kurasa & Huduma',
            'title': 'Idhini ya Maombi ya Mikopo',
            'subtitle': 'Kagua maombi mapya, wadhamini, na idhinisha mikopo',
            'url': reverse('loans:applications'),
            'icon': 'fa-solid fa-scale-balanced',
            'badge': 'Mikopo',
            'keywords': ['mikopo', 'idhini', 'maombi', 'loans', 'applications', 'kukopa']
        },
        {
            'category': 'Kurasa & Huduma',
            'title': 'Dawati Kuu la Mweka Hazina',
            'subtitle': 'Usimamizi wa mtaji, hisa, akiba na miamala ya benki',
            'url': reverse('savings:treasury_portal'),
            'icon': 'fa-solid fa-vault',
            'badge': 'Hazina',
            'keywords': ['hazina', 'treasury', 'fedha', 'pesa', 'mtaji', 'bank']
        },
        {
            'category': 'Kurasa & Huduma',
            'title': 'Daftari la Wanachama',
            'subtitle': 'Orodha ya wanachama wote, namba za NIDA na usajili',
            'url': reverse('loans:members_directory'),
            'icon': 'fa-solid fa-users',
            'badge': 'Wanachama',
            'keywords': ['wanachama', 'daftari', 'directory', 'members', 'usajili', 'orodha']
        },
        {
            'category': 'Kurasa & Huduma',
            'title': 'Daftari la Hisa (Shares Ledger)',
            'subtitle': 'Kumbukumbu ya ununuzi wa hisa na makisio ya gawio',
            'url': reverse('savings:shares_ledger'),
            'icon': 'fa-solid fa-coins',
            'badge': 'Hisa',
            'keywords': ['hisa', 'shares', 'gawio', 'ununuzi', 'mtaji']
        },
        {
            'category': 'Kurasa & Huduma',
            'title': 'Daftari la Akiba za Wanachama',
            'subtitle': 'Kumbukumbu ya amana za akiba za lazima na hiari',
            'url': reverse('savings:savings_ledger'),
            'icon': 'fa-solid fa-piggy-bank',
            'badge': 'Akiba',
            'keywords': ['akiba', 'savings', 'amana', 'kuweka']
        },
        {
            'category': 'Kurasa & Huduma',
            'title': 'Marejesho ya Mikopo (Repayments)',
            'subtitle': 'Orodha ya marejesho yote ya mikopo na baki za madeni',
            'url': reverse('savings:repayments_ledger'),
            'icon': 'fa-solid fa-money-bill-transfer',
            'badge': 'Marejesho',
            'keywords': ['marejesho', 'repayments', 'rejesho', 'kulipa', 'madeni']
        },
        {
            'category': 'Kurasa & Huduma',
            'title': 'Data Science Risk Assessment',
            'subtitle': 'Tathmini ya kiakili ya hatari za mikopo na alama za uaminifu',
            'url': reverse('analytics:risk_assessment'),
            'icon': 'fa-solid fa-brain',
            'badge': 'Risk AI',
            'keywords': ['risk', 'alama', 'credit score', 'hatari', 'data science', 'analytics']
        },
        {
            'category': 'Kurasa & Huduma',
            'title': 'Ripoti Kuu ya Mfumo & Excel',
            'subtitle': 'Hakiki taarifa zote za wanachama na pakua ripoti ya Excel',
            'url': reverse('analytics:reports'),
            'icon': 'fa-solid fa-file-invoice',
            'badge': 'Ripoti',
            'keywords': ['ripoti', 'excel', 'reports', 'export', 'download', 'taarifa']
        },
        {
            'category': 'Kurasa & Huduma',
            'title': 'Utawala wa Mfumo (System Admin)',
            'subtitle': 'Usimamizi wa akaunti za watumiaji, manenosiri na vigezo vya VICOBA',
            'url': reverse('analytics:system_admin'),
            'icon': 'fa-solid fa-users-gear',
            'badge': 'Utawala',
            'keywords': ['utawala', 'admin', 'system admin', 'watumiaji', 'users', 'kanuni', 'rules']
        },
        {
            'category': 'Kurasa & Huduma',
            'title': 'Mipangilio ya Wasifu & Rangi za Mfumo',
            'subtitle': 'Badilisha wasifu, picha, nenosiri na palette ya rangi za mfumo',
            'url': reverse('members:settings'),
            'icon': 'fa-solid fa-gear',
            'badge': 'Mipangilio',
            'keywords': ['mipangilio', 'settings', 'profile', 'picha', 'wasifu', 'nenosiri', 'rangi', 'palette', 'color']
        },
        {
            'category': 'Kurasa & Huduma',
            'title': 'Akaunti Yangu ya Mwanachama',
            'subtitle': 'Kituo binafsi cha hisa, akiba, mikopo na udhamini',
            'url': reverse('members:my_account'),
            'icon': 'fa-solid fa-user-circle',
            'badge': 'Wasifu',
            'keywords': ['akaunti', 'account', 'yangu', 'wasifu', 'portal']
        },
        {
            'category': 'Kurasa & Huduma',
            'title': 'Mikopo Yangu Binafsi',
            'subtitle': 'Tazama mikopo uliyoomba na tuma maombi mapya ya mkopo',
            'url': reverse('members:my_loans'),
            'icon': 'fa-solid fa-receipt',
            'badge': 'Mikopo Yangu',
            'keywords': ['mikopo yangu', 'my loans', 'omba mkopo', 'deni langu']
        },
        {
            'category': 'Kurasa & Huduma',
            'title': 'Udhamini Wangu (Pledged Guarantees)',
            'subtitle': 'Mikopo ya wanachama wenzako uliyoidhamini kwa hisa zako',
            'url': reverse('members:my_guarantees'),
            'icon': 'fa-solid fa-handshake',
            'badge': 'Udhamini',
            'keywords': ['udhamini', 'guarantees', 'dhamana', 'wadhamini']
        },
        {
            'category': 'Kurasa & Huduma',
            'title': 'Hifadhidata ya Django (Admin Console)',
            'subtitle': 'Mazingira ya moja kwa moja ya database console',
            'url': '/admin/',
            'icon': 'fa-solid fa-database',
            'badge': 'Database',
            'keywords': ['console', 'django', 'hifadhidata', 'database']
        },
    ]

    results = []

    if not query:
        # Return suggested pages when search input is empty
        for p in system_pages[:6]:
            results.append({
                'category': 'Kurasa za Haraka',
                'title': p['title'],
                'subtitle': p['subtitle'],
                'url': p['url'],
                'icon': p['icon'],
                'badge': p['badge'],
                'badge_color': 'info',
            })
        return JsonResponse({'results': results, 'total_count': len(results), 'query': ''})

    q_lower = query.lower()

    # 1. Search Navigation Pages & Shortcuts
    if category in ['all', 'pages']:
        for p in system_pages:
            matched = (
                q_lower in p['title'].lower() or
                q_lower in p['subtitle'].lower() or
                any(q_lower in kw for kw in p['keywords'])
            )
            if matched:
                results.append({
                    'category': 'Kurasa & Huduma',
                    'title': p['title'],
                    'subtitle': p['subtitle'],
                    'url': p['url'],
                    'icon': p['icon'],
                    'badge': p['badge'],
                    'badge_color': 'info',
                })

    # 2. Search Wanachama (Members)
    if category in ['all', 'members']:
        members = Member.objects.filter(
            Q(first_name__icontains=query) |
            Q(last_name__icontains=query) |
            Q(member_number__icontains=query) |
            Q(phone_number__icontains=query) |
            Q(national_id_nida__icontains=query)
        ).select_related('user')[:8]

        for m in members:
            results.append({
                'category': 'Wanachama (Members)',
                'title': f"{m.full_name} ({m.member_number})",
                'subtitle': f"{m.get_role_display()} • Simu: {m.phone_number} • NIDA: {m.national_id_nida or 'Haina'}",
                'url': f"{reverse('loans:members_directory')}?search={m.member_number}",
                'icon': 'fa-solid fa-user-check' if m.status == Member.Status.ACTIVE else 'fa-solid fa-user-xmark',
                'badge': m.get_status_display(),
                'badge_color': 'success' if m.status == Member.Status.ACTIVE else 'secondary',
            })

    # 3. Search Mikopo (Loans)
    if category in ['all', 'loans']:
        loans = Loan.objects.filter(
            Q(loan_code__icontains=query) |
            Q(purpose__icontains=query) |
            Q(member__first_name__icontains=query) |
            Q(member__last_name__icontains=query) |
            Q(member__member_number__icontains=query)
        ).select_related('member')[:8]

        for l in loans:
            results.append({
                'category': 'Mikopo (Loans)',
                'title': f"Mkopo {l.loan_code} — {l.member.full_name}",
                'subtitle': f"Kiasi: TZS {l.principal_amount:,.0f} • Baki: TZS {l.remaining_balance:,.0f} • {l.purpose}",
                'url': reverse('loans:applications') if request.user.is_staff or getattr(getattr(request.user, 'vicoba_profile', None), 'role', '') in ['CHAIRPERSON', 'SECRETARY', 'TREASURER'] else reverse('members:my_loans'),
                'icon': 'fa-solid fa-scale-balanced',
                'badge': l.get_status_display(),
                'badge_color': 'warning' if l.status == Loan.Status.PENDING else ('success' if l.status == Loan.Status.DISBURSED else 'info'),
            })

    # 4. Search Miamala & Fedha (Shares & Repayments)
    if category in ['all', 'finance']:
        # Shares
        shares = SharePurchase.objects.filter(
            Q(reference_code__icontains=query) |
            Q(member__first_name__icontains=query) |
            Q(member__last_name__icontains=query) |
            Q(member__member_number__icontains=query)
        ).select_related('member')[:5]

        for s in shares:
            results.append({
                'category': 'Miamala ya Hisa',
                'title': f"Ununuzi wa Hisa: {s.member.full_name} ({s.shares_count} hisa)",
                'subtitle': f"Jumla: TZS {s.total_amount:,.0f} • Ref: {s.reference_code or 'Taslimu'} • {s.purchase_date}",
                'url': f"{reverse('savings:shares_ledger')}?search={s.reference_code or s.member.member_number}",
                'icon': 'fa-solid fa-coins',
                'badge': 'Hisa',
                'badge_color': 'info',
            })

        # Repayments
        repayments = LoanRepayment.objects.filter(
            Q(reference_code__icontains=query) |
            Q(loan__loan_code__icontains=query) |
            Q(loan__member__first_name__icontains=query) |
            Q(loan__member__last_name__icontains=query)
        ).select_related('loan', 'loan__member')[:5]

        for r in repayments:
            results.append({
                'category': 'Marejesho ya Mikopo',
                'title': f"Rejesho {r.loan.loan_code} — {r.loan.member.full_name}",
                'subtitle': f"Kiasi: TZS {r.amount_paid:,.0f} • Ref: {r.reference_code or 'Taslimu'} • Tarehe: {r.payment_date}",
                'url': f"{reverse('savings:repayments_ledger')}?search={r.reference_code or r.loan.loan_code}",
                'icon': 'fa-solid fa-money-bill-wave',
                'badge': 'Rejesho',
                'badge_color': 'success',
            })

    return JsonResponse({
        'results': results,
        'total_count': len(results),
        'query': query
    })


from .content_service import get_system_content, save_system_content, is_user_admin


def about_view(request):
    """
    Kuhusu Mfumo / Sisi (About Page).
    Visible to all actors. Admin can edit.
    """
    content = get_system_content()
    is_admin = is_user_admin(request.user)

    if request.method == 'POST' and is_admin:
        about = content.get('about', {})
        about['group_name'] = request.POST.get('group_name', about.get('group_name', '')).strip()
        about['registration_number'] = request.POST.get('registration_number', about.get('registration_number', '')).strip()
        about['established_year'] = request.POST.get('established_year', about.get('established_year', '')).strip()
        about['vision'] = request.POST.get('vision', about.get('vision', '')).strip()
        about['mission'] = request.POST.get('mission', about.get('mission', '')).strip()
        about['history'] = request.POST.get('history', about.get('history', '')).strip()

        v1_t = request.POST.get('val1_title', '').strip()
        v1_d = request.POST.get('val1_desc', '').strip()
        v2_t = request.POST.get('val2_title', '').strip()
        v2_d = request.POST.get('val2_desc', '').strip()
        v3_t = request.POST.get('val3_title', '').strip()
        v3_d = request.POST.get('val3_desc', '').strip()
        v4_t = request.POST.get('val4_title', '').strip()
        v4_d = request.POST.get('val4_desc', '').strip()

        new_vals = []
        for t, d in [(v1_t, v1_d), (v2_t, v2_d), (v3_t, v3_d), (v4_t, v4_d)]:
            if t:
                new_vals.append({'title': t, 'desc': d})
        if new_vals:
            about['core_values'] = new_vals

        content['about'] = about
        save_system_content(content)
        messages.success(request, "Taarifa za Kuhusu Mfumo zimehifadhiwa kikamilifu!")
        return redirect('analytics:about')

    return render(request, 'analytics/about.html', {
        'about': content.get('about', {}),
        'is_admin': is_admin,
        'active_tab': 'about'
    })


def rules_view(request):
    """
    Kanuni na Masharti ya VICOBA (VICOBA Rules & Regulations / Katiba).
    Visible to all actors. Admin can add, edit, or delete rules.
    """
    content = get_system_content()
    is_admin = is_user_admin(request.user)

    if request.method == 'POST' and is_admin:
        action = request.POST.get('action')
        rules = content.get('rules', [])

        if action == 'add_rule':
            title = request.POST.get('title', '').strip()
            category = request.POST.get('category', 'Kanuni Kuu').strip()
            rule_content = request.POST.get('content', '').strip()
            icon = request.POST.get('icon', 'fa-scale-balanced').strip()

            if title and rule_content:
                new_id = max([r.get('id', 0) for r in rules] or [0]) + 1
                rules.append({
                    'id': new_id,
                    'title': title,
                    'category': category,
                    'content': rule_content,
                    'icon': icon
                })
                content['rules'] = rules
                save_system_content(content)
                messages.success(request, f"Kanuni mpya '{title}' imeongezwa kikamilifu!")

        elif action == 'edit_rule':
            rule_id = int(request.POST.get('rule_id', '0') or '0')
            title = request.POST.get('title', '').strip()
            category = request.POST.get('category', '').strip()
            rule_content = request.POST.get('content', '').strip()
            icon = request.POST.get('icon', '').strip()

            for r in rules:
                if r.get('id') == rule_id:
                    if title: r['title'] = title
                    if category: r['category'] = category
                    if rule_content: r['content'] = rule_content
                    if icon: r['icon'] = icon
                    break
            content['rules'] = rules
            save_system_content(content)
            messages.success(request, "Mabadiliko ya kanuni yamehifadhiwa!")

        elif action == 'delete_rule':
            rule_id = int(request.POST.get('rule_id', '0') or '0')
            content['rules'] = [r for r in rules if r.get('id') != rule_id]
            save_system_content(content)
            messages.success(request, "Kanuni imefutwa kikamilifu!")

        return redirect('analytics:rules')

    return render(request, 'analytics/rules.html', {
        'rules': content.get('rules', []),
        'is_admin': is_admin,
        'active_tab': 'rules'
    })


def support_view(request):
    """
    Msaada, Mawasiliano na Maswali Yanayoulizwa Mara kwa Mara (Support & Help Center).
    Visible to all actors.
    - Admin (Chairperson/Superuser) can edit general contacts, leadership contacts, and FAQs.
    - Members can submit Live Support Tickets and track responses.
    - Leadership (Chairperson & Secretary) can review, reply, and resolve tickets.
    """
    content = get_system_content()
    is_admin = is_user_admin(request.user)
    user_profile = getattr(request.user, 'vicoba_profile', None) if request.user.is_authenticated else None
    is_leader = is_admin or (user_profile and user_profile.role in [Member.Role.CHAIRPERSON, Member.Role.SECRETARY, Member.Role.TREASURER])

    support = content.get('support', {})
    contacts = support.get('contacts', {})

    # Fetch real live leadership members from DB
    chair_member = Member.objects.filter(role=Member.Role.CHAIRPERSON).select_related('user').first()
    sec_member = Member.objects.filter(role=Member.Role.SECRETARY).select_related('user').first()
    tres_member = Member.objects.filter(role=Member.Role.TREASURER).select_related('user').first()

    # Dynamic leaders list
    leaders = [
        {
            'role': 'Mwenyekiti',
            'role_key': 'CHAIRPERSON',
            'name': chair_member.full_name if chair_member else "Jimmy John",
            'phone': chair_member.phone_number if chair_member else "+255 753 207 386",
            'email': (chair_member.user.email if (chair_member and chair_member.user and chair_member.user.email) else "whildady014@gmail.com"),
            'member': chair_member
        },
        {
            'role': 'Katibu',
            'role_key': 'SECRETARY',
            'name': sec_member.full_name if sec_member else "Jimson John",
            'phone': sec_member.phone_number if sec_member else "+255 754 000 004",
            'email': (sec_member.user.email if (sec_member and sec_member.user and sec_member.user.email) else "jimsonjohn014@gmail.com"),
            'member': sec_member
        },
        {
            'role': 'Mweka Hazina',
            'role_key': 'TREASURER',
            'name': tres_member.full_name if tres_member else "seth mgaya",
            'phone': tres_member.phone_number if tres_member else "+255 616 448 070",
            'email': (tres_member.user.email if (tres_member and tres_member.user and tres_member.user.email) else "hazina@kobaflow.co.tz"),
            'member': tres_member
        }
    ]

    if request.method == 'POST':
        action = request.POST.get('action')

        if action == 'update_support' and is_admin:
            # 1. Update general contacts
            contacts['phone'] = request.POST.get('phone', contacts.get('phone', '')).strip()
            contacts['alt_phone'] = request.POST.get('alt_phone', contacts.get('alt_phone', '')).strip()
            contacts['whatsapp'] = request.POST.get('whatsapp', contacts.get('whatsapp', '')).strip()
            contacts['email'] = request.POST.get('email', contacts.get('email', '')).strip()
            contacts['office_location'] = request.POST.get('office_location', contacts.get('office_location', '')).strip()
            contacts['meeting_schedule'] = request.POST.get('meeting_schedule', contacts.get('meeting_schedule', '')).strip()

            # 2. Update leadership contacts & synchronize with DB Member profiles
            chair_phone = request.POST.get('chair_phone', '').strip()
            chair_email = request.POST.get('chair_email', '').strip()
            if chair_member:
                if chair_phone:
                    chair_member.phone_number = chair_phone
                if chair_email and chair_member.user:
                    chair_member.user.email = chair_email
                    chair_member.user.save(update_fields=['email'])
                chair_member.save(update_fields=['phone_number'] if chair_phone else None)

            sec_phone = request.POST.get('sec_phone', '').strip()
            sec_email = request.POST.get('sec_email', '').strip()
            if sec_member:
                if sec_phone:
                    sec_member.phone_number = sec_phone
                if sec_email and sec_member.user:
                    sec_member.user.email = sec_email
                    sec_member.user.save(update_fields=['email'])
                sec_member.save(update_fields=['phone_number'] if sec_phone else None)

            tres_phone = request.POST.get('tres_phone', '').strip()
            tres_email = request.POST.get('tres_email', '').strip()
            if tres_member:
                if tres_phone:
                    tres_member.phone_number = tres_phone
                if tres_email and tres_member.user:
                    tres_member.user.email = tres_email
                    tres_member.user.save(update_fields=['email'])
                tres_member.save(update_fields=['phone_number'] if tres_phone else None)

            # Persist to system_content.json
            content_leaders = [
                {
                    'role': 'Mwenyekiti',
                    'name': chair_member.full_name if chair_member else "Jimmy John",
                    'phone': chair_phone or (chair_member.phone_number if chair_member else "+255 753 207 386"),
                    'email': chair_email or (chair_member.user.email if (chair_member and chair_member.user and chair_member.user.email) else "whildady014@gmail.com")
                },
                {
                    'role': 'Katibu',
                    'name': sec_member.full_name if sec_member else "Jimson John",
                    'phone': sec_phone or (sec_member.phone_number if sec_member else "+255 754 000 004"),
                    'email': sec_email or (sec_member.user.email if (sec_member and sec_member.user and sec_member.user.email) else "jimsonjohn014@gmail.com")
                },
                {
                    'role': 'Mweka Hazina',
                    'name': tres_member.full_name if tres_member else "seth mgaya",
                    'phone': tres_phone or (tres_member.phone_number if tres_member else "+255 616 448 070"),
                    'email': tres_email or (tres_member.user.email if (tres_member and tres_member.user and tres_member.user.email) else "hazina@kobaflow.co.tz")
                }
            ]

            support['contacts'] = contacts
            support['leaders'] = content_leaders
            content['support'] = support
            save_system_content(content)
            messages.success(request, "Taarifa zote za Mawasiliano ya Msaada na Viongozi zimesasishwa kikamilifu!")
            return redirect('analytics:support')

        elif action == 'send_ticket':
            sender_name = request.POST.get('name', '').strip()
            phone = request.POST.get('phone', '').strip()
            email = request.POST.get('email', '').strip()
            subject = request.POST.get('subject', '').strip()
            message_text = request.POST.get('message', '').strip()
            priority = request.POST.get('priority', SupportTicket.Priority.MEDIUM).strip()

            if priority not in SupportTicket.Priority.values:
                priority = SupportTicket.Priority.MEDIUM

            if user_profile:
                if not sender_name:
                    sender_name = user_profile.full_name
                if not phone:
                    phone = user_profile.phone_number
                if not email and request.user.email:
                    email = request.user.email

            if not sender_name or not phone or not subject or not message_text:
                messages.error(request, "Tafadhali jaza taarifa zote muhimu kuwasilisha ujumbe wa msaada.")
                return redirect('analytics:support')

            ticket = SupportTicket.objects.create(
                member=user_profile,
                sender_name=sender_name,
                phone_number=phone,
                email=email,
                subject=subject,
                message=message_text,
                priority=priority,
                status=SupportTicket.Status.OPEN
            )

            # In-app notifications to Chairperson and Secretary
            leaders_to_notify = Member.objects.filter(
                role__in=[Member.Role.CHAIRPERSON, Member.Role.SECRETARY]
            ).select_related('user')
            for ldr in leaders_to_notify:
                if ldr.user:
                    SystemNotification.objects.create(
                        user=ldr.user,
                        title=f"📩 Tiketi Mpya ya Msaada ({ticket.ticket_number})",
                        message=f"{sender_name} ({phone}) ametuma ujumbe: '{subject}'. Bofya hapa kuupitia.",
                        notification_type='INFO',
                        icon='fa-headset',
                        link='/support/'
                    )

            # Notification to sender if logged in
            if request.user.is_authenticated:
                SystemNotification.objects.create(
                    user=request.user,
                    title=f"✅ Tiketi Yako ya Msaada Imepokelewa ({ticket.ticket_number})",
                    message=f"Kichwa: '{subject}'. Ujumbe wako umepokelewa na uongozi unaufanyia kazi.",
                    notification_type='SUCCESS',
                    icon='fa-circle-check',
                    link='/support/'
                )

            messages.success(
                request,
                f"Asante {sender_name}! Tiketi yako ya msaada Namba {ticket.ticket_number} imewasilishwa kwa uongozi."
            )
            return redirect('analytics:support')

        elif action == 'respond_ticket' and is_leader:
            ticket_id = request.POST.get('ticket_id')
            ticket = get_object_or_404(SupportTicket, id=ticket_id)
            admin_response = request.POST.get('admin_response', '').strip()
            new_status = request.POST.get('status', SupportTicket.Status.RESOLVED).strip()

            if new_status in SupportTicket.Status.values:
                ticket.status = new_status
            ticket.admin_response = admin_response
            ticket.responded_by = user_profile
            ticket.responded_at = timezone.now()
            ticket.save()

            # Send notification to ticket owner if member
            if ticket.member and ticket.member.user:
                SystemNotification.objects.create(
                    user=ticket.member.user,
                    title=f"💬 Jibu Rasmi: Tiketi {ticket.ticket_number}",
                    message=f"Uongozi umejibu tatizo lako '{ticket.subject}': \"{admin_response[:100]}...\". Bofya kuona jibu.",
                    notification_type='SUCCESS',
                    icon='fa-reply',
                    link='/support/'
                )

            messages.success(request, f"Jibu la tiketi {ticket.ticket_number} limehifadhiwa kikamilifu!")
            return redirect('analytics:support')

        elif action == 'delete_ticket' and is_admin:
            ticket_id = request.POST.get('ticket_id')
            ticket = get_object_or_404(SupportTicket, id=ticket_id)
            t_num = ticket.ticket_number
            ticket.delete()
            messages.success(request, f"Tiketi {t_num} imefutwa kikamilifu.")
            return redirect('analytics:support')

        elif action == 'add_faq' and is_admin:
            q = request.POST.get('question', '').strip()
            a = request.POST.get('answer', '').strip()
            if q and a:
                faqs = support.get('faqs', [])
                new_id = max([f.get('id', 0) for f in faqs] or [0]) + 1
                faqs.append({'id': new_id, 'q': q, 'a': a})
                support['faqs'] = faqs
                content['support'] = support
                save_system_content(content)
                messages.success(request, "Swali na Jibu (FAQ) limeongezwa!")
            return redirect('analytics:support')

        elif action == 'delete_faq' and is_admin:
            faq_id = int(request.POST.get('faq_id', '0') or '0')
            support['faqs'] = [f for f in support.get('faqs', []) if f.get('id') != faq_id]
            content['support'] = support
            save_system_content(content)
            messages.success(request, "Swali la FAQ limefutwa!")
            return redirect('analytics:support')

    # Tickets for leadership view
    tickets = SupportTicket.objects.select_related('member', 'responded_by').all() if is_leader else None
    open_tickets_count = SupportTicket.objects.filter(status__in=[SupportTicket.Status.OPEN, SupportTicket.Status.IN_PROGRESS]).count() if is_leader else 0

    # User tickets if authenticated
    my_tickets = SupportTicket.objects.filter(member=user_profile).select_related('responded_by').order_by('-created_at') if user_profile else None

    return render(request, 'analytics/support.html', {
        'support': support,
        'contacts': contacts,
        'leaders': leaders,
        'chair_member': chair_member,
        'sec_member': sec_member,
        'tres_member': tres_member,
        'is_admin': is_admin,
        'is_leader': is_leader,
        'tickets': tickets,
        'open_tickets_count': open_tickets_count,
        'my_tickets': my_tickets,
        'active_tab': 'support'
    })


