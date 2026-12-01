from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import User
from django.contrib import messages
from django.db.models import Sum, Q, Count
from datetime import date, timedelta
from decimal import Decimal
from apps.members.models import Member
from apps.members.services import get_next_member_number, create_system_notification, notify_member
from .models import Loan, LoanGuarantor, MeetingSession, MeetingAttendance
from apps.savings.models import FinePenalty, WelfareClaim, VicobaCycle, PaymentMethod


@login_required(login_url='/login/')
def secretary_portal_view(request):
    """
    Dedicated Secretary & Operations Portal for Katibu.
    Strictly protected: Accessible only by Katibu (Secretary) or Mwenyekiti (Chairperson/Admin).
    """
    user = request.user
    profile = getattr(user, 'vicoba_profile', None)
    is_secretary = profile and profile.role == Member.Role.SECRETARY
    is_chairperson = user.is_superuser or (profile and profile.role == Member.Role.CHAIRPERSON)

    if not (is_secretary or is_chairperson):
        messages.error(request, "🚫 ZUIO LA USALAMA: Huna mamlaka ya kuingia kwenye Lango la Katibu (Secretary Portal).")
        return redirect('members:my_account')

    if request.method == 'POST':
        action = request.POST.get('action')

        try:
            # 1. Approve Loan
            if action == 'approve_loan':
                loan_id = request.POST.get('loan_id')
                loan = get_object_or_404(Loan, id=loan_id)
                loan.status = Loan.Status.DISBURSED
                loan.disbursement_date = date.today()
                loan.due_date = date.today() + timedelta(days=loan.duration_months * 30)
                loan.save()
                from apps.members.services import notify_member
                notify_member(
                    loan.member,
                    title=f"🎉 Mkopo Wako Umeidhinishwa ({loan.loan_code})",
                    message=f"Hongera! Mkopo wako {loan.loan_code} wa TZS {loan.principal_amount:,.0f} umeidhinishwa na Katibu na Mwenyekiti na upo tayari kwa malipo.",
                    notification_type="success",
                    icon="fa-circle-check",
                    link="/members/my-loans/"
                )
                messages.success(request, f"Mkopo {loan.loan_code} wa TZS {loan.principal_amount:,.0f} kwa {loan.member.full_name} umeidhinishwa na kutolewa!")
                return redirect('loans:secretary_portal')

            # 2. Reject Loan
            elif action == 'reject_loan':
                loan_id = request.POST.get('loan_id')
                loan = get_object_or_404(Loan, id=loan_id)
                member = loan.member
                code = loan.loan_code
                loan.delete()
                from apps.members.services import notify_member
                notify_member(
                    member,
                    title=f"❌ Ombi la Mkopo Halijaidhinishwa",
                    message=f"Ombi lako la mkopo {code} halikupitishwa na uongozi wa VICOBA.",
                    notification_type="danger",
                    icon="fa-circle-xmark",
                    link="/members/my-loans/"
                )
                messages.warning(request, f"Ombi la mkopo limekataliwa na kuondolewa.")
                return redirect('loans:secretary_portal')

            # 3. Add Member from Secretary Desk
            elif action == 'add_member':
                first_name = request.POST.get('first_name', '').strip()
                last_name = request.POST.get('last_name', '').strip()
                phone_number = request.POST.get('phone_number', '').strip()
                national_id = request.POST.get('national_id', '').strip()
                role = request.POST.get('role', Member.Role.MEMBER)

                from apps.members.services import is_phone_already_registered
                if phone_number and is_phone_already_registered(phone_number):
                    messages.error(request, f"Hitilafu: Namba ya simu '{phone_number}' tayari imeshasajiliwa kwa mwanachama mwingine.")
                    return redirect('loans:secretary_portal')

                member_number = get_next_member_number("VCB")
                username = f"{first_name.lower()}{Member.objects.count() + 1}"
                if User.objects.filter(username=username).exists():
                    username = f"{first_name.lower()}_{Member.objects.count() + 1}"

                user = User.objects.create_user(
                    username=username,
                    password="vicoba123",
                    first_name=first_name,
                    last_name=last_name
                )

                Member.objects.create(
                    user=user,
                    member_number=member_number,
                    first_name=first_name,
                    last_name=last_name,
                    phone_number=phone_number or "+255700000000",
                    national_id_nida=national_id,
                    date_joined=date.today(),
                    role=role,
                    status=Member.Status.ACTIVE
                )
                create_system_notification(
                    user=user,
                    title="Karibu KobaFlow VICOBA! 🎉",
                    message=f"Hongera {first_name}! Umesajiliwa katika VICOBA. Namba yako ya uanachama ni {member_number}. Akaunti yako ipo tayari.",
                    notification_type="success",
                    icon="fa-circle-check",
                    link="/members/my-account/"
                )
                messages.success(request, f"Mwanachama mpya {first_name} {last_name} ({member_number}) amesajiliwa! Username: {username} | Password: vicoba123")
                return redirect('loans:secretary_portal')

            # 4. Toggle Member Status (Active / Suspended)
            elif action == 'toggle_status':
                member_id = request.POST.get('member_id')
                member = get_object_or_404(Member, id=member_id)
                if member.status == Member.Status.ACTIVE:
                    member.status = Member.Status.SUSPENDED
                    messages.warning(request, f"Mwanachama {member.full_name} amesimamishwa.")
                else:
                    member.status = Member.Status.ACTIVE
                    messages.success(request, f"Mwanachama {member.full_name} amerejeshwa kuwa hai.")
                member.save()
                return redirect('loans:secretary_portal')

            # 5. Edit Member Details (CRUD - Update)
            elif action == 'change_role':
                current_actor = getattr(request.user, 'vicoba_profile', None)
                is_admin = request.user.is_superuser or (current_actor and current_actor.role == Member.Role.CHAIRPERSON)
                if not is_admin:
                    messages.error(request, "🚫 ZUIO LA USALAMA: Mwenyekiti pekee ndiye mwenye mamlaka ya kubadili wadhifa wa mwanachama.")
                    return redirect('loans:members_directory')

                member_id = request.POST.get('member_id')
                new_role = request.POST.get('role', '').strip()
                member = get_object_or_404(Member, id=member_id)

                if new_role in Member.Role.values:
                    old_role_display = member.get_role_display()
                    member.role = new_role
                    member.save()

                    if member.user:
                        member.user.is_staff = (new_role in [Member.Role.CHAIRPERSON, Member.Role.TREASURER, Member.Role.SECRETARY])
                        member.user.is_superuser = (new_role == Member.Role.CHAIRPERSON)
                        member.user.save()

                        from apps.members.models import SystemNotification
                        link = '/members/my-account/'
                        icon = 'fa-user'
                        ntype = 'info'
                        if new_role == Member.Role.TREASURER:
                            link = '/treasury/'
                            icon = 'fa-vault'
                            ntype = 'success'
                            title = "🎉 Uteuzi wa Wadhifa: Mweka Hazina (Treasurer)"
                            msg = f"Hongera sana {member.first_name}! Mwenyekiti amekuteua rasmi kuwa Mweka Hazina. Akaunti yako imesasishwa na una mamlaka ya kusimamia Hazina."
                        elif new_role == Member.Role.SECRETARY:
                            link = '/secretary/'
                            icon = 'fa-pen-nib'
                            ntype = 'info'
                            title = "📋 Uteuzi wa Wadhifa: Katibu (Secretary)"
                            msg = f"Hongera sana {member.first_name}! Mwenyekiti amekuteua rasmi kuwa Katibu. Akaunti yako imesasishwa na una mamlaka ya kusimamia Sekretarieti."
                        elif new_role == Member.Role.CHAIRPERSON:
                            link = '/'
                            icon = 'fa-crown'
                            ntype = 'warning'
                            title = "👑 Uongozi Mkuu: Mwenyekiti"
                            msg = f"Hongera sana {member.first_name}! Wadhifa wako umesasishwa kuwa Mwenyekiti."
                        else:
                            title = "Taarifa ya Wadhifa"
                            msg = f"Wadhifa wako sasa ni Mwanachama wa Kawaida."

                        SystemNotification.objects.create(
                            user=member.user,
                            title=title,
                            message=msg,
                            notification_type=ntype,
                            icon=icon,
                            link=link
                        )

                    messages.success(request, f"Wadhifa wa {member.full_name} ({member.member_number}) umebadilishwa kuwa {member.get_role_display()} kikamilifu!")
                return redirect('loans:members_directory')

            elif action == 'edit_member':
                member_id = request.POST.get('member_id')
                member = get_object_or_404(Member, id=member_id)
                member.first_name = request.POST.get('first_name', member.first_name).strip()
                member.last_name = request.POST.get('last_name', member.last_name).strip()
                
                new_phone = request.POST.get('phone_number', '').strip()
                if new_phone:
                    from apps.members.services import is_phone_already_registered
                    if is_phone_already_registered(new_phone, exclude_member_id=member.id):
                        messages.error(request, f"Hitilafu: Namba ya simu '{new_phone}' tayari inatumiwa na mwanachama mwingine.")
                        return redirect('loans:secretary_portal')
                    member.phone_number = new_phone

                member.national_id_nida = request.POST.get('national_id', member.national_id_nida).strip()
                new_role = request.POST.get('role', member.role).strip()
                new_status = request.POST.get('status', member.status).strip()

                # Only Chairperson / Admin can modify roles
                current_actor = getattr(request.user, 'vicoba_profile', None)
                is_admin = request.user.is_superuser or (current_actor and current_actor.role == Member.Role.CHAIRPERSON)
                if new_role and new_role != member.role:
                    if not is_admin:
                        messages.error(request, "🚫 ZUIO LA USALAMA: Mwenyekiti pekee ndiye mwenye mamlaka ya kubadili wadhifa wa mwanachama.")
                        return redirect('loans:secretary_portal')
                    if new_role in Member.Role.values:
                        old_role_name = member.get_role_display()
                        member.role = new_role
                        if member.user:
                            member.user.is_staff = (new_role in [Member.Role.CHAIRPERSON, Member.Role.TREASURER, Member.Role.SECRETARY])
                            member.user.is_superuser = (new_role == Member.Role.CHAIRPERSON)
                            member.user.save()

                            from apps.members.models import SystemNotification
                            SystemNotification.objects.create(
                                user=member.user,
                                title="Uteuzi wa Wadhifa Mpya",
                                message=f"Hongera! Wadhifa wako umebadilishwa na Mwenyekiti kutoka {old_role_name} kuwa {member.get_role_display()}.",
                                notification_type="SYSTEM"
                            )

                if new_status in Member.Status.values:
                    member.status = new_status
                member.save()

                if member.user:
                    member.user.first_name = member.first_name
                    member.user.last_name = member.last_name
                    member.user.save()

                messages.success(request, f"Taarifa za {member.full_name} zimesasishwa.")
                return redirect('loans:secretary_portal')

            # 6. Delete Member (CRUD - Delete)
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
                        return redirect('loans:secretary_portal')
                    if admin_key != 'KOBAFLOW-ADMIN-2026':
                        messages.error(request, "🚫 ZUIO LA USALAMA: Kufuta akaunti ya Mwenyekiti/Admin mwingine kunahitaji Admin Master Key (KOBAFLOW-ADMIN-2026)!")
                        return redirect('loans:secretary_portal')

                name = member.full_name
                num = member.member_number
                user_obj = member.user
                member.delete()
                if user_obj:
                    user_obj.delete()
                messages.warning(request, f"Mwanachama {name} ({num}) amefutwa.")
                return redirect('loans:secretary_portal')

            # 7. Record Meeting Session (Vikao na Muhtasari)
            elif action == 'record_meeting':
                session_number = int(request.POST.get('session_number', '1'))
                title = request.POST.get('title', '').strip()
                meeting_date = request.POST.get('meeting_date') or date.today()
                agenda = request.POST.get('agenda', '').strip()
                minutes_text = request.POST.get('minutes', '').strip()
                
                MeetingSession.objects.create(
                    session_number=session_number,
                    title=title or f"Kikao cha Wiki {session_number}",
                    meeting_date=meeting_date,
                    agenda=agenda,
                    minutes=minutes_text,
                    created_by=profile
                )
                messages.success(request, f"Kikao #{session_number} kimesajiliwa na muhtasari umehifadhiwa!")
                return redirect('loans:secretary_portal')

            # 8. Record Meeting Attendance (Mahudhurio)
            elif action == 'record_attendance':
                session_id = request.POST.get('session_id')
                member_id = request.POST.get('member_id')
                status = request.POST.get('status', MeetingAttendance.Status.PRESENT)
                notes = request.POST.get('notes', '').strip()
                
                session = get_object_or_404(MeetingSession, id=session_id)
                member = get_object_or_404(Member, id=member_id)
                MeetingAttendance.objects.update_or_create(
                    session=session,
                    member=member,
                    defaults={'status': status, 'notes': notes}
                )
                # Update total present count
                session.total_attendance = session.attendances.filter(status=MeetingAttendance.Status.PRESENT).count()
                session.save()
                from apps.members.services import notify_member
                notify_member(
                    member,
                    title=f"📋 Mahudhurio ya Kikao #{session.session_number}",
                    message=f"Mahudhurio yako katika Kikao #{session.session_number} ({session.title}) yamerekodiwa kama: '{status}'.",
                    notification_type="info",
                    icon="fa-clipboard-user",
                    link="/members/my-account/"
                )
                messages.success(request, f"Mahudhurio ya {member.full_name} yamerekodiwa ({status})!")
                return redirect('loans:secretary_portal')

            # 9. Issue Disciplinary Fine (Faini ya Kikaoni / Nidhamu)
            elif action == 'issue_fine':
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
                issuer_title = profile.get_role_display() if profile else "Mwenyekiti"
                notify_member(
                    member,
                    title="⚠️ Umetozwa Faini ya Kikaoni",
                    message=f"Umetozwa faini ya TZS {amount:,.0f} ({fine_obj.get_category_display()}) na {issuer_title}. Maelezo: {notes or fine_obj.get_category_display()}. Tafadhali wasilisha malipo au ripoti hapa.",
                    notification_type="danger",
                    icon="fa-gavel",
                    link="/members/my-fines/"
                )
                messages.warning(request, f"Faini ya TZS {amount:,.0f} imetozwa kwa {member.full_name} ({category})!")
                return redirect('loans:secretary_portal')

            # 10. Pay / Confirm Fine Payment from Secretary Desk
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
                issuer_title = profile.get_role_display() if profile else "Uongozi"
                notify_member(
                    fine.member,
                    title="✅ Malipo ya Faini Yamethibitishwa",
                    message=f"Malipo ya faini yako ya TZS {fine.amount:,.0f} ({fine.get_category_display()}) yamethibitishwa na {issuer_title}.",
                    notification_type="success",
                    icon="fa-receipt",
                    link="/members/my-fines/"
                )
                messages.success(request, f"Malipo ya Faini ya TZS {fine.amount:,.0f} kwa {fine.member.full_name} yamethibitishwa kikamilifu!")
                return redirect('loans:secretary_portal')

            # 11. Delete / Cancel Fine
            elif action == 'delete_fine':
                fine_id = request.POST.get('fine_id')
                fine = get_object_or_404(FinePenalty, id=fine_id)
                member_name = fine.member.full_name
                amount_val = fine.amount
                fine.delete()
                messages.warning(request, f"Faini ya TZS {amount_val:,.0f} ya {member_name} imefutwa.")
                return redirect('loans:secretary_portal')

            # 12. Submit Welfare Emergency Claim
            elif action == 'submit_welfare':
                member_id = request.POST.get('member_id')
                claim_type = request.POST.get('claim_type', WelfareClaim.ClaimType.BEREAVEMENT)
                amount_requested = Decimal(request.POST.get('amount_requested', '50000.00'))
                notes = request.POST.get('notes', '').strip()
                member = get_object_or_404(Member, id=member_id)
                WelfareClaim.objects.create(
                    member=member,
                    claim_type=claim_type,
                    amount_requested=amount_requested,
                    claim_date=date.today(),
                    notes=notes
                )
                from apps.members.services import notify_member
                notify_member(
                    member,
                    title="🛡️ Dai la Mfuko wa Jamii Limewasilishwa",
                    message=f"Dai lako la dharura la Mfuko wa Jamii (TZS {amount_requested:,.0f}) limewasilishwa kwa uongozi na linasubiri idhini.",
                    notification_type="info",
                    icon="fa-hand-holding-heart",
                    link="/members/my-account/"
                )
                messages.info(request, f"Dai la dharura la Mfuko wa Jamii (TZS {amount_requested:,.0f}) kwa {member.full_name} limewasilishwa!")
                return redirect('loans:secretary_portal')

        except Exception as e:
            messages.error(request, f"Hitilafu: {e}")

    # Loans awaiting approval
    pending_loans = Loan.objects.filter(status=Loan.Status.PENDING).select_related('member').prefetch_related('guarantors', 'guarantors__guarantor')

    # Active running loans
    active_loans = Loan.objects.filter(status=Loan.Status.DISBURSED).select_related('member')

    # All members directory
    members = Member.objects.all().order_by('member_number')

    # === NOTIFICATION SYSTEM for Katibu ===
    notifications = []
    pending_count_val = pending_loans.count()
    if pending_count_val > 0:
        notifications.append({
            'type': 'warning',
            'icon': 'fa-file-invoice',
            'msg': f'Maombi {pending_count_val} ya mikopo yanasubiri ukaguzi na idhini yako.'
        })

    current_actor = getattr(request.user, 'vicoba_profile', None)
    is_chairperson_or_admin = request.user.is_superuser or (current_actor and current_actor.role == Member.Role.CHAIRPERSON)

    meeting_sessions = MeetingSession.objects.all().order_by('-session_number')[:10]
    recent_fines = FinePenalty.objects.all().select_related('member').order_by('-created_at')[:15]
    recent_welfare = WelfareClaim.objects.all().select_related('member').order_by('-claim_date')[:15]
    total_fines_pending = FinePenalty.objects.filter(is_paid=False).aggregate(total=Sum('amount'))['total'] or Decimal('0.00')
    total_meetings = MeetingSession.objects.count()

    context = {
        'pending_loans': pending_loans,
        'active_loans': active_loans,
        'members': members,
        'total_members': members.count(),
        'pending_count': pending_loans.count(),
        'meeting_sessions': meeting_sessions,
        'recent_fines': recent_fines,
        'recent_welfare': recent_welfare,
        'total_fines_pending': total_fines_pending,
        'total_meetings': total_meetings,
        'active_tab': 'secretary',
        'portal_alerts': notifications,
        'payment_methods': PaymentMethod.choices,
        'fine_categories': FinePenalty.Category.choices,
        'is_chairperson_or_admin': is_chairperson_or_admin,
    }
    return render(request, 'loans/secretary_portal.html', context)


@login_required(login_url='/login/')
def loan_applications_view(request):
    """
    Dedicated Loan Applications Page for Katibu / Chairperson.
    Full-width review desk for all pending loan requests with guarantor details,
    credit reliability inspection, and SweetAlert2 approve/reject actions.
    """
    if request.method == 'POST':
        action = request.POST.get('action')
        try:
            if action == 'approve_loan':
                loan_id = request.POST.get('loan_id')
                loan = get_object_or_404(Loan, id=loan_id)
                loan.status = Loan.Status.DISBURSED
                loan.disbursement_date = date.today()
                loan.due_date = date.today() + timedelta(days=loan.duration_months * 30)
                loan.save()
                from apps.members.services import notify_member
                notify_member(
                    loan.member,
                    title=f"🎉 Mkopo Wako Umeidhinishwa ({loan.loan_code})",
                    message=f"Hongera! Mkopo wako {loan.loan_code} wa TZS {loan.principal_amount:,.0f} umeidhinishwa na Katibu na Mwenyekiti na upo tayari.",
                    notification_type="success",
                    icon="fa-circle-check",
                    link="/members/my-loans/"
                )
                messages.success(request, f"Mkopo {loan.loan_code} wa TZS {loan.principal_amount:,.0f} kwa {loan.member.full_name} umeidhinishwa!")
                return redirect('loans:applications')

            elif action == 'reject_loan':
                loan_id = request.POST.get('loan_id')
                loan = get_object_or_404(Loan, id=loan_id)
                member = loan.member
                name = member.full_name
                code = loan.loan_code
                loan.delete()
                from apps.members.services import notify_member
                notify_member(
                    member,
                    title="❌ Ombi la Mkopo Halikuidhinishwa",
                    message=f"Ombi lako la mkopo {code} halikupitishwa na uongozi wa kikundi.",
                    notification_type="danger",
                    icon="fa-circle-xmark",
                    link="/members/my-loans/"
                )
                messages.warning(request, f"Ombi la mkopo la {name} limekataliwa.")
                return redirect('loans:applications')
        except Exception as e:
            messages.error(request, f"Hitilafu: {e}")

    pending_loans = Loan.objects.filter(status=Loan.Status.PENDING).select_related('member').prefetch_related('guarantors', 'guarantors__guarantor')
    active_loans = Loan.objects.filter(status=Loan.Status.DISBURSED).select_related('member')

    context = {
        'pending_loans': pending_loans,
        'active_loans': active_loans,
        'pending_count': pending_loans.count(),
        'active_tab': 'loan_applications',
    }
    return render(request, 'loans/loan_applications.html', context)


@login_required(login_url='/login/')
def members_directory_view(request):
    """
    Dedicated Member Directory Page for Katibu / Chairperson.
    Full roster with instant search, role badges, NIDA numbers, status toggle,
    registration of new members, and CRUD edit/delete modals.
    """
    if request.method == 'POST':
        action = request.POST.get('action')
        try:
            if action == 'add_member':
                first_name = request.POST.get('first_name', '').strip()
                last_name = request.POST.get('last_name', '').strip()
                phone_number = request.POST.get('phone_number', '').strip()
                national_id = request.POST.get('national_id', '').strip()
                role = request.POST.get('role', Member.Role.MEMBER)

                member_number = get_next_member_number("VCB")
                username = f"{first_name.lower()}{Member.objects.count() + 1}"
                if User.objects.filter(username=username).exists():
                    username = f"{first_name.lower()}_{Member.objects.count() + 1}"

                user = User.objects.create_user(
                    username=username,
                    password="vicoba123",
                    first_name=first_name,
                    last_name=last_name
                )
                Member.objects.create(
                    user=user,
                    member_number=member_number,
                    first_name=first_name,
                    last_name=last_name,
                    phone_number=phone_number or "+255700000000",
                    national_id_nida=national_id,
                    date_joined=date.today(),
                    role=role
                )
                create_system_notification(
                    user=user,
                    title="Karibu KobaFlow VICOBA! 🎉",
                    message=f"Hongera {first_name}! Umesajiliwa katika VICOBA. Namba yako ya uanachama ni {member_number}. Akaunti yako ipo tayari.",
                    notification_type="success",
                    icon="fa-circle-check",
                    link="/members/my-account/"
                )
                messages.success(request, f"Mwanachama {first_name} {last_name} ({member_number}) amesajiliwa kikamilifu!")
                return redirect('loans:members_directory')

            elif action == 'toggle_status':
                member_id = request.POST.get('member_id')
                member = get_object_or_404(Member, id=member_id)
                member.status = Member.Status.INACTIVE if member.status == Member.Status.ACTIVE else Member.Status.ACTIVE
                member.save()
                messages.info(request, f"Hali ya {member.full_name} imebadilishwa kuwa {member.get_status_display()}.")
                return redirect('loans:members_directory')

            elif action == 'change_role':
                current_actor = getattr(request.user, 'vicoba_profile', None)
                is_admin = request.user.is_superuser or (current_actor and current_actor.role == Member.Role.CHAIRPERSON)
                if not is_admin:
                    messages.error(request, "🚫 ZUIO LA USALAMA: Mwenyekiti pekee ndiye mwenye mamlaka ya kubadili wadhifa wa mwanachama.")
                    return redirect('loans:members_directory')

                member_id = request.POST.get('member_id')
                new_role = request.POST.get('role', '').strip()
                member = get_object_or_404(Member, id=member_id)

                if new_role in Member.Role.values:
                    old_role_display = member.get_role_display()
                    member.role = new_role
                    member.save()

                    if member.user:
                        member.user.is_staff = (new_role in [Member.Role.CHAIRPERSON, Member.Role.TREASURER, Member.Role.SECRETARY])
                        member.user.is_superuser = (new_role == Member.Role.CHAIRPERSON)
                        member.user.save()

                        from apps.members.models import SystemNotification
                        link = '/members/my-account/'
                        icon = 'fa-user'
                        ntype = 'info'
                        if new_role == Member.Role.TREASURER:
                            link = '/treasury/'
                            icon = 'fa-vault'
                            ntype = 'success'
                            title = "🎉 Uteuzi wa Wadhifa: Mweka Hazina (Treasurer)"
                            msg = f"Hongera sana {member.first_name}! Mwenyekiti amekuteua rasmi kuwa Mweka Hazina. Akaunti yako imesasishwa na una mamlaka ya kusimamia Hazina."
                        elif new_role == Member.Role.SECRETARY:
                            link = '/secretary/'
                            icon = 'fa-pen-nib'
                            ntype = 'info'
                            title = "📋 Uteuzi wa Wadhifa: Katibu (Secretary)"
                            msg = f"Hongera sana {member.first_name}! Mwenyekiti amekuteua rasmi kuwa Katibu. Akaunti yako imesasishwa na una mamlaka ya kusimamia Sekretarieti."
                        elif new_role == Member.Role.CHAIRPERSON:
                            link = '/'
                            icon = 'fa-crown'
                            ntype = 'warning'
                            title = "👑 Uongozi Mkuu: Mwenyekiti"
                            msg = f"Hongera sana {member.first_name}! Wadhifa wako umesasishwa kuwa Mwenyekiti."
                        else:
                            title = "Taarifa ya Wadhifa"
                            msg = f"Wadhifa wako sasa ni Mwanachama wa Kawaida."

                        SystemNotification.objects.create(
                            user=member.user,
                            title=title,
                            message=msg,
                            notification_type=ntype,
                            icon=icon,
                            link=link
                        )

                    messages.success(request, f"Wadhifa wa {member.full_name} ({member.member_number}) umebadilishwa kuwa {member.get_role_display()} kikamilifu!")
                return redirect('loans:members_directory')

            elif action == 'edit_member':
                member_id = request.POST.get('member_id')
                member = get_object_or_404(Member, id=member_id)
                member.first_name = request.POST.get('first_name', member.first_name).strip()
                member.last_name = request.POST.get('last_name', member.last_name).strip()
                member.phone_number = request.POST.get('phone_number', member.phone_number).strip()
                member.national_id_nida = request.POST.get('national_id', '').strip()
                member.save()
                if member.user:
                    member.user.first_name = member.first_name
                    member.user.last_name = member.last_name
                    member.user.save()
                messages.success(request, f"Taarifa za {member.full_name} zimesasishwa.")
                return redirect('loans:members_directory')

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
                        return redirect('loans:members_directory')
                    if admin_key != 'KOBAFLOW-ADMIN-2026':
                        messages.error(request, "🚫 ZUIO LA USALAMA: Kufuta akaunti ya Mwenyekiti/Admin mwingine kunahitaji Admin Master Key (KOBAFLOW-ADMIN-2026)!")
                        return redirect('loans:members_directory')

                name = member.full_name
                num = member.member_number
                user_obj = member.user
                member.delete()
                if user_obj:
                    user_obj.delete()
                messages.warning(request, f"Mwanachama {name} ({num}) amefutwa.")
                return redirect('loans:members_directory')
        except Exception as e:
            messages.error(request, f"Hitilafu: {e}")

    # Search filter (supports both ?q= and ?search=)
    query = (request.GET.get('search') or request.GET.get('q') or '').strip()
    members = Member.objects.filter(user__isnull=False).order_by('member_number')
    if query:
        members = members.filter(
            first_name__icontains=query
        ) | members.filter(
            last_name__icontains=query
        ) | members.filter(
            member_number__icontains=query
        )

    current_actor = getattr(request.user, 'vicoba_profile', None)
    is_chairperson_or_admin = request.user.is_superuser or (current_actor and current_actor.role == Member.Role.CHAIRPERSON)

    context = {
        'members': members,
        'total_members': members.count(),
        'query': query,
        'active_tab': 'members_directory',
        'payment_methods': PaymentMethod.choices,
        'fine_categories': FinePenalty.Category.choices,
        'is_chairperson_or_admin': is_chairperson_or_admin,
    }
    return render(request, 'loans/members_directory.html', context)
