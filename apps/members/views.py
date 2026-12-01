import re
import random
import json
import urllib.parse
import urllib.request
from datetime import date, timedelta
from decimal import Decimal
from django.shortcuts import render, redirect, get_object_or_404
from django.http import JsonResponse
from django.contrib.auth import authenticate, login, logout, update_session_auth_hash
from django.contrib.auth.models import User
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db.models import Sum
from django.utils import timezone
from django.conf import settings
from django.urls import reverse
from django.core.mail import send_mail

from .models import Member, SystemNotification, EmailVerificationCode
from .services import (
    mark_notification_as_read,
    mark_all_notifications_as_read,
    get_user_member_profile,
    notify_member,
    notify_role,
    create_system_notification
)
from .sms_service import format_tanzania_phone, mask_phone_number, send_otp_sms
from apps.savings.models import SharePurchase, SavingsDeposit, SocialFundContribution, FinePenalty, PaymentMethod
from apps.loans.models import Loan, LoanGuarantor, LoanRepayment
from apps.analytics.services import VicobaAnalyticsService


def clean_phone_number(raw_phone):
    """Normalizes phone number to digits only, handling +255, 0, 255 prefixes."""
    digits = re.sub(r'\D', '', str(raw_phone or ''))
    if digits.startswith('255') and len(digits) >= 12:
        return digits[3:]
    elif digits.startswith('0') and len(digits) == 10:
        return digits[1:]
    return digits


def find_user_by_login_input(login_input):
    """
    Finds a user by Email or Phone number (with fallback to username).
    Matches various phone formats: 0712345678, +255712345678, 255712345678, 0712 345 678.
    """
    if not login_input:
        return None

    clean_input = str(login_input).strip()

    # 1. Match Email directly (case-insensitive)
    if '@' in clean_input:
        user_by_email = User.objects.filter(email__iexact=clean_input).first()
        if user_by_email:
            return user_by_email

    # 2. Match Phone Number
    digits = re.sub(r'\D', '', clean_input)
    if len(digits) >= 8:
        normalized_query = clean_phone_number(clean_input)
        # Prevent collisions from empty or dummy placeholders
        dummy_numbers = ['+255700000000', '255700000000', '0700000000', '']
        if normalized_query and normalized_query not in dummy_numbers:
            for member in Member.objects.all():
                if member.phone_number:
                    m_normalized = clean_phone_number(member.phone_number)
                    if m_normalized and m_normalized not in dummy_numbers and m_normalized == normalized_query:
                        if member.user:
                            return member.user
                        else:
                            u, _ = User.objects.get_or_create(
                                username=f"user_{member.member_number.lower().replace('-', '_')}",
                                defaults={
                                    'first_name': member.first_name,
                                    'last_name': member.last_name,
                                    'email': f"{member.member_number.lower()}@vicoba.co.tz"
                                }
                            )
                            member.user = u
                            member.save()
                            return u

    # 3. Match by email even if no @ symbol was detected or by username fallback
    user = User.objects.filter(email__iexact=clean_input).first()
    if not user:
        user = User.objects.filter(username__iexact=clean_input).first()
    return user


def send_styled_otp_email(recipient_email, code, recipient_name="Mwanachama"):
    """
    Sends an ultra-modern, official fintech verification email
    inspired by Spotify, Apple, and Linear design standards with official KobaFlow branding.
    """
    now_eat = (timezone.now() + timedelta(hours=3)).strftime("%d/%m/%Y saa %H:%M")
    expires_eat = (timezone.now() + timedelta(hours=3, minutes=10)).strftime("%H:%M")
    
    subject = f"🔐 {code} ni kodi yako ya uthibitisho | KobaFlow Security"
    
    html_content = f"""
    <!DOCTYPE html>
    <html lang="sw">
    <head>
        <meta charset="utf-8">
        <meta name="viewport" content="width=device-width, initial-scale=1.0">
        <title>KobaFlow Security Code</title>
        <style>
            body {{
                margin: 0;
                padding: 0;
                background-color: #060a17;
                font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, Helvetica, Arial, sans-serif;
                color: #ffffff;
                -webkit-font-smoothing: antialiased;
            }}
            table {{ border-collapse: collapse; }}
            .email-wrapper {{
                width: 100%;
                background-color: #060a17;
                padding: 40px 16px;
            }}
            .email-container {{
                max-width: 580px;
                margin: 0 auto;
                background: linear-gradient(180deg, #0d152d 0%, #080d1e 100%);
                border: 1px solid rgba(56, 189, 248, 0.28);
                border-radius: 28px;
                overflow: hidden;
                box-shadow: 0 30px 80px rgba(0, 0, 0, 0.8), 0 0 40px rgba(56, 189, 248, 0.12);
            }}
            .email-header {{
                padding: 36px 36px 20px 36px;
                border-bottom: 1px solid rgba(255, 255, 255, 0.06);
            }}
            .brand-logo-table td {{
                vertical-align: middle;
            }}
            .logo-icon-box {{
                width: 44px;
                height: 44px;
                background: linear-gradient(135deg, #38bdf8 0%, #6366f1 100%);
                border-radius: 14px;
                text-align: center;
                line-height: 44px;
                display: inline-block;
                box-shadow: 0 4px 18px rgba(56, 189, 248, 0.45);
            }}
            .brand-title {{
                font-size: 24px;
                font-weight: 800;
                color: #ffffff;
                letter-spacing: -0.5px;
                margin-left: 12px;
                display: inline-block;
                vertical-align: middle;
            }}
            .brand-accent {{
                color: #38bdf8;
            }}
            .security-pill {{
                display: inline-block;
                background: rgba(56, 189, 248, 0.12);
                border: 1px solid rgba(56, 189, 248, 0.35);
                color: #38bdf8;
                padding: 5px 14px;
                border-radius: 20px;
                font-size: 11px;
                font-weight: 700;
                letter-spacing: 0.8px;
                text-transform: uppercase;
            }}
            .email-body {{
                padding: 36px;
            }}
            .hero-greeting {{
                font-size: 22px;
                font-weight: 800;
                color: #ffffff;
                margin: 0 0 12px 0;
                letter-spacing: -0.3px;
            }}
            .hero-text {{
                font-size: 14.5px;
                line-height: 1.65;
                color: #94a3b8;
                margin: 0 0 26px 0;
            }}
            .otp-card {{
                background: linear-gradient(135deg, #091024 0%, #060a18 100%);
                border: 2px solid #38bdf8;
                border-radius: 22px;
                padding: 30px 24px;
                text-align: center;
                margin: 28px 0;
                box-shadow: 0 15px 40px rgba(0, 0, 0, 0.5), inset 0 0 25px rgba(56, 189, 248, 0.08);
            }}
            .otp-eyebrow {{
                font-size: 11.5px;
                font-weight: 700;
                color: #94a3b8;
                text-transform: uppercase;
                letter-spacing: 2px;
                margin-bottom: 10px;
            }}
            .otp-digits {{
                font-family: 'SF Mono', Monaco, Menlo, Consolas, monospace;
                font-size: 46px;
                font-weight: 800;
                letter-spacing: 16px;
                color: #38bdf8;
                text-indent: 16px;
                text-shadow: 0 0 25px rgba(56, 189, 248, 0.6);
                padding: 8px 0;
                user-select: all;
            }}
            .otp-timer {{
                margin-top: 12px;
                font-size: 12.5px;
                color: #f59e0b;
                font-weight: 600;
            }}
            .auto-verify-tip {{
                background: rgba(56, 189, 248, 0.06);
                border-left: 3px solid #38bdf8;
                padding: 12px 16px;
                border-radius: 0 12px 12px 0;
                font-size: 13px;
                color: #cbd5e1;
                line-height: 1.5;
                margin-bottom: 26px;
            }}
            .security-box {{
                background: rgba(15, 23, 42, 0.7);
                border: 1px solid rgba(245, 158, 11, 0.35);
                border-radius: 18px;
                padding: 20px 22px;
                margin-top: 24px;
            }}
            .security-box-title {{
                font-size: 13px;
                font-weight: 700;
                color: #fbbf24;
                margin-bottom: 10px;
            }}
            .security-list {{
                margin: 0;
                padding-left: 18px;
                color: #94a3b8;
                font-size: 12.5px;
                line-height: 1.6;
            }}
            .meta-table {{
                width: 100%;
                border-top: 1px solid rgba(255, 255, 255, 0.08);
                margin-top: 30px;
                padding-top: 16px;
                font-size: 12px;
                color: #64748b;
            }}
            .email-footer {{
                background: rgba(8, 13, 30, 0.85);
                border-top: 1px solid rgba(255, 255, 255, 0.06);
                padding: 28px 36px;
                text-align: center;
                font-size: 12px;
                color: #64748b;
                line-height: 1.6;
            }}
            .footer-links a {{
                color: #38bdf8;
                text-decoration: none;
                margin: 0 8px;
            }}
        </style>
    </head>
    <body>
        <div class="email-wrapper">
            <div class="email-container">
                <!-- Header with Modern Logo -->
                <div class="email-header">
                    <table width="100%">
                        <tr>
                            <td>
                                <table class="brand-logo-table">
                                    <tr>
                                        <td>
                                            <div class="logo-icon-box">
                                                <svg width="24" height="24" viewBox="0 0 24 24" fill="none" style="vertical-align: middle; display: inline-block;">
                                                    <path d="M12 2L2 7l10 5 10-5-10-5zM2 17l10 5 10-5M2 12l10 5 10-5" stroke="#ffffff" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"/>
                                                </svg>
                                            </div>
                                        </td>
                                        <td>
                                            <span class="brand-title">KobaFlow <span class="brand-accent">VICOBA</span></span>
                                        </td>
                                    </tr>
                                </table>
                            </td>
                            <td align="right">
                                <span class="security-pill">SECURITY GATEWAY</span>
                            </td>
                        </tr>
                    </table>
                </div>

                <!-- Body Content -->
                <div class="email-body">
                    <h1 class="hero-greeting">Habari {recipient_name},</h1>
                    <p class="hero-text">
                        Tumepokea ombi la kuingia au kuthibitisha akaunti yako kwenye mfumo wa kisasa wa <strong>KobaFlow VICOBA & SACCOS</strong>. Tafadhali tumia kodi hii ya tarakimu 6 iliyo salama kukamilisha uthibitisho:
                    </p>

                    <!-- Spotify / Fintech Style 6-Digit OTP Box -->
                    <div class="otp-card">
                        <div class="otp-eyebrow">Namba Yako ya Uthibitisho (One-Time Passcode)</div>
                        <div class="otp-digits">{code}</div>
                        <div class="otp-timer">
                            ⏱️ Kodi hii itamalizika saa <strong>{expires_eat} EAT</strong> (Dakika 10 kuanzia sasa)
                        </div>
                    </div>

                    <div class="auto-verify-tip">
                        💡 <strong>Ushauri:</strong> Unaweza kunakili (Copy) kodi hii na kui-paste mara moja kwenye vyumba vya namba, au kuiandika. Mfumo unajithibitisha wenyewe (Auto-Verify) mara tu tarakimu ya 6 inapoingia!
                    </div>

                    <!-- Fintech Security Advisory Box -->
                    <div class="security-box">
                        <div class="security-box-title">
                            🛡️ Miongozo ya Kulinda Mtaji Wako na Akaunti:
                        </div>
                        <ul class="security-list">
                            <li>Kamwe <strong>usimpe mtu mwingine yeyote</strong> kodi hii — iwe ni mwanachama, kiongozi, au afisa wa KobaFlow.</li>
                            <li>KobaFlow haitawahi kukupigia simu wala kukuuliza kodi hii kupitia WhatsApp au SMS.</li>
                            <li>Ikiwa hukuomba kodi hii, mtu mwingine huenda anajaribu kuingia kwenye akaunti yako. Ingia kwenye mfumo na ubadilishe nenosiri lako mara moja.</li>
                        </ul>
                    </div>

                    <!-- Session Metadata Table -->
                    <table class="meta-table">
                        <tr>
                            <td align="left">Muda: <strong>{now_eat} EAT</strong></td>
                            <td align="center">Seva: <strong>KobaFlow TZ-Cloud</strong></td>
                            <td align="right">Eneo: <strong>Tanzania</strong></td>
                        </tr>
                    </table>
                </div>

                <!-- Official Footer -->
                <div class="email-footer">
                    <p style="margin: 0 0 10px 0; color: #94a3b8; font-weight: 600;">
                        KobaFlow &bull; Smart VICOBA & SACCOS Operating System
                    </p>
                    <p style="margin: 0 0 14px 0; font-size: 11px;">
                        Barua pepe hii imetumwa moja kwa moja kutoka kwenye mfumo wa kiusalama wa KobaFlow. Tafadhali usijibu barua pepe hii (No-Reply dispatch).
                    </p>
                    <div class="footer-links">
                        <a href="mailto:msaada@vicoba.co.tz">Msaada na Huduma</a> &bull;
                        <a href="#">Sera ya Faragha</a> &bull;
                        <a href="#">Sheria na Vigezo</a>
                    </div>
                    <p style="margin: 16px 0 0 0; font-size: 11px; color: #475569;">
                        &copy; 2026 KobaFlow Technologies Inc. Jamhuri ya Muungano wa Tanzania.
                    </p>
                </div>
            </div>
        </div>
    </body>
    </html>
    """
    
    plain_content = f"""
===================================================================
KOBAFLOW VICOBA & SACCOS | SECURITY VERIFICATION CODE
===================================================================

Habari {recipient_name},

Kodi yako ya uthibitisho wa KobaFlow (One-Time Passcode) ni:

    >>>  {code}  <<<

Muda wa Mwisho: Kodi hii itamalizika saa {expires_eat} EAT (Dakika 10).

Tahadhari ya Usalama:
- Kamwe usimpe mtu yeyote kodi hii.
- KobaFlow haitawahi kukuuliza kodi yako ya siri kupitia simu au WhatsApp.
- Kama hukuomba kodi hii, tafadhali badilisha nenosiri lako haraka.

Muda wa Ombi: {now_eat} EAT
Seva: KobaFlow Cloud Security Gateway

===================================================================
(c) 2026 KobaFlow Technologies Inc. Jamhuri ya Muungano wa Tanzania.
===================================================================
"""
    
    try:
        send_mail(
            subject=subject,
            message=plain_content,
            html_message=html_content,
            from_email=settings.DEFAULT_FROM_EMAIL,
            recipient_list=[recipient_email],
            fail_silently=False
        )
        return True
    except Exception as e:
        print(f"KobaFlow Alert: send_mail notice ({e}). Code {code} preserved in session and database.")
        try:
            from django.core.mail.backends.console import EmailBackend as ConsoleBackend
            from django.core.mail import EmailMultiAlternatives
            console_backend = ConsoleBackend()
            fallback_msg = EmailMultiAlternatives(
                subject, plain_content, settings.DEFAULT_FROM_EMAIL, [recipient_email], connection=console_backend
            )
            fallback_msg.attach_alternative(html_content, "text/html")
            fallback_msg.send()
        except Exception:
            pass
        return False


def redirect_user_by_role(user):
    """
    Intelligently routes users to their dedicated dashboard based on their role:
    - Regular Member -> /my-account/
    - Treasurer -> /treasury/
    - Secretary -> /secretary/
    - Chairperson / Admin -> / (Executive Dashboard)
    """
    if hasattr(user, 'vicoba_profile') and user.vicoba_profile:
        role = user.vicoba_profile.role
        if role == Member.Role.MEMBER:
            return redirect('members:my_account')
        elif role == Member.Role.TREASURER:
            return redirect('treasury')
        elif role == Member.Role.SECRETARY:
            return redirect('secretary')
        elif role == Member.Role.CHAIRPERSON:
            return redirect('analytics:dashboard')
    if user.is_superuser:
        return redirect('analytics:dashboard')
    return redirect('members:my_account')


def login_view(request):
    """
    Ultra-modern Login View.
    Authenticates users strictly via:
    - Email address OR Phone Number + Password
    - Username + Password (fallback for administrators)
    Then automatically redirects each actor to their dedicated dashboard.
    """
    if request.method == 'POST':
        login_input = request.POST.get('identifier', '').strip() or request.POST.get('username', '').strip()
        password = request.POST.get('password', '').strip()

        if not login_input or not password:
            messages.error(request, "Tafadhali jaza barua pepe/namba ya simu pamoja na nenosiri.")
            return render(request, 'auth/login.html')

        user = find_user_by_login_input(login_input)
        auth_user = None

        if user:
            auth_user = authenticate(request, username=user.username, password=password)
        else:
            auth_user = authenticate(request, username=login_input, password=password)

        if auth_user is not None:
            login(request, auth_user)
            get_user_member_profile(auth_user)
            messages.success(request, f"Karibu tena, {auth_user.first_name or auth_user.username}!")
            return redirect_user_by_role(auth_user)
        else:
            messages.error(request, "Nenosiri si sahihi, au akaunti haijapatikana. Tafadhali hakiki taarifa zako au tumia Verification Code.")

    return render(request, 'auth/login.html')


def send_otp_view(request):
    """
    AJAX API endpoint: Generates and sends a 6-digit OTP code to the user's mobile phone (SMS) or email.
    Accepts Email or Phone Number.
    """
    if request.method != 'POST':
        return JsonResponse({'success': False, 'message': 'Ombi haliruhusiwi (Method not allowed).'}, status=405)

    identifier = request.POST.get('identifier', '').strip()
    if not identifier:
        # Fallback to session phone or email if called without identifier (e.g. from "Tuma Tena" button)
        identifier = request.session.get('auth_otp_phone') or request.session.get('auth_otp_email') or ''

    if not identifier:
        return JsonResponse({'success': False, 'message': 'Tafadhali weka barua pepe au namba yako ya simu.'})

    user = find_user_by_login_input(identifier)
    phone_number = ''
    recipient_email = ''

    if user:
        recipient_email = user.email.strip() if user.email else ''
        if hasattr(user, 'vicoba_profile') and user.vicoba_profile and user.vicoba_profile.phone_number:
            phone_number = user.vicoba_profile.phone_number

    if not recipient_email and '@' in identifier:
        recipient_email = identifier.strip()
        if user:
            user.email = recipient_email
            user.save()

    if not phone_number and not ('@' in identifier):
        phone_number = identifier.strip()

    if not recipient_email and not phone_number:
        return JsonResponse({
            'success': False,
            'message': 'Hakuna akaunti yenye taarifa hizi. Tafadhali hakiki au jisajili kwanza.'
        })

    # Rate Limiting & Abuse Prevention: 30-second cooldown per target to protect SMS credits
    clean_p = format_tanzania_phone(phone_number) if phone_number else ''
    recent_otp = None
    if clean_p:
        recent_otp = EmailVerificationCode.objects.filter(phone_number=clean_p).order_by('-created_at').first()
    elif recipient_email:
        recent_otp = EmailVerificationCode.objects.filter(email__iexact=recipient_email).order_by('-created_at').first()

    if recent_otp and (timezone.now() - recent_otp.created_at).total_seconds() < 30:
        remaining = int(30 - (timezone.now() - recent_otp.created_at).total_seconds())
        return JsonResponse({
            'success': False,
            'message': f"Tafadhali subiri sekunde {remaining} kabla ya kuomba kodi nyingine ya usalama."
        })

    code = f"{random.randint(100000, 999999)}"
    expires_at = timezone.now() + timedelta(minutes=10)

    # Invalidate previous unused codes for this email or phone
    if recipient_email:
        EmailVerificationCode.objects.filter(email__iexact=recipient_email, is_used=False).update(is_used=True)
    if phone_number:
        clean_p = format_tanzania_phone(phone_number)
        EmailVerificationCode.objects.filter(phone_number=clean_p, is_used=False).update(is_used=True)

    EmailVerificationCode.objects.create(
        email=recipient_email,
        phone_number=format_tanzania_phone(phone_number) if phone_number else '',
        user=user,
        code=code,
        expires_at=expires_at
    )

    request.session['auth_otp_code'] = code
    request.session['auth_otp_email'] = recipient_email
    request.session['auth_otp_phone'] = phone_number
    if user:
        request.session['auth_otp_user_id'] = user.id
    request.session.modified = True

    user_name = (user.first_name or user.username) if user else "Mwanachama"

    # Send SMS if phone number available
    if phone_number:
        sms_res = send_otp_sms(phone_number, code, user_name)
        request.session['trial_sms_preview'] = {
            'phone': phone_number,
            'code': code,
            'mode': sms_res.get('mode', 'simulation'),
            'message': sms_res.get('message', '')
        }
        request.session.modified = True

    # Send Email if email available
    if recipient_email:
        send_styled_otp_email(recipient_email, code, user_name)

    masked_p = mask_phone_number(phone_number) if phone_number else ''
    masked_e = ''
    if recipient_email and '@' in recipient_email:
        parts = recipient_email.split('@')
        uname, domain = parts[0], parts[1]
        masked_name = uname[0] + ('*' * max(1, len(uname) - 2)) + (uname[-1] if len(uname) > 1 else '')
        masked_e = f"{masked_name}@{domain}"

    if masked_p and masked_e:
        msg = f"Kodi ya uthibitisho imetumwa kwenye SMS ({masked_p}) na Barua pepe ({masked_e})."
    elif masked_p:
        msg = f"Kodi ya uthibitisho imetumwa kupitia SMS kwenye namba yako ({masked_p})."
    else:
        msg = f"Kodi ya uthibitisho imetumwa kwenye barua pepe ({masked_e})."

    return JsonResponse({
        'success': True,
        'message': msg,
        'masked_email': masked_e,
        'masked_phone': masked_p
    })


def verify_otp_view(request):
    """
    AJAX API endpoint: Verifies the 6-digit OTP code.
    If valid, authenticates and logs in the user, then returns role-based redirect URL.
    """
    if request.method != 'POST':
        return JsonResponse({'success': False, 'message': 'Method not allowed.'}, status=405)

    code = request.POST.get('code', '').strip().replace(' ', '')
    if not code or len(code) != 6:
        return JsonResponse({'success': False, 'message': 'Tafadhali weka kodi kamili ya tarakimu 6.'})

    otp_record = EmailVerificationCode.objects.filter(code=code, is_used=False).order_by('-created_at').first()

    user = None
    if otp_record and otp_record.is_valid():
        user = otp_record.user
        if not user and otp_record.email:
            user = User.objects.filter(email__iexact=otp_record.email).first()
        if not user and otp_record.phone_number:
            user = find_user_by_login_input(otp_record.phone_number)
        otp_record.is_used = True
        otp_record.save()
    elif request.session.get('auth_otp_code') == code:
        user_id = request.session.get('auth_otp_user_id')
        if user_id:
            user = User.objects.filter(id=user_id).first()
        if not user and request.session.get('auth_otp_email'):
            user = User.objects.filter(email__iexact=request.session.get('auth_otp_email')).first()
        if not user and request.session.get('auth_otp_phone'):
            user = find_user_by_login_input(request.session.get('auth_otp_phone'))
        request.session.pop('auth_otp_code', None)
        request.session.modified = True

    if user:
        login(request, user, backend='django.contrib.auth.backends.ModelBackend')
        member = get_user_member_profile(user)
        messages.success(request, f"Karibu tena, {user.first_name or user.username}!")

        # Enforce role integrity and permissions strictly without cross-mutating
        role = member.role if member else Member.Role.MEMBER
        if role == Member.Role.CHAIRPERSON:
            user.is_superuser = True
            user.is_staff = True
            user.save()
            redirect_url = '/'
        elif role == Member.Role.TREASURER:
            user.is_staff = True
            user.is_superuser = False
            user.save()
            redirect_url = '/treasury/'
        elif role == Member.Role.SECRETARY:
            user.is_staff = True
            user.is_superuser = False
            user.save()
            redirect_url = '/secretary/'
        else:
            if not user.is_superuser:
                user.is_staff = False
            user.save()
            redirect_url = '/my-account/'

        return JsonResponse({
            'success': True,
            'message': 'Uthibitisho umekamilika kikamilifu!',
            'redirect_url': redirect_url
        })
    else:
        return JsonResponse({
            'success': False,
            'message': 'Kodi uliyoweka si sahihi au muda wake umekwisha. Tafadhali jaribu tena au tuma kodi mpya.'
        })


def verify_otp_page_view(request):
    """
    Dedicated Split-Screen Verification Page (/auth/verify/).
    Left side: 6 animated slideshow pictures and fintech descriptions.
    Right side: 6 modern digit boxes ("vyumba vya namba") with Auto-Advance, Paste, and Auto-Verify.
    Supports both SMS Mobile Phone verification and Email verification.
    """
    email = request.session.get('auth_otp_email', '')
    phone = request.session.get('auth_otp_phone', '')

    if not email and not phone:
        messages.info(request, "Tafadhali jisajili au ingia kwanza kupata kodi ya uthibitisho.")
        return redirect('members:register')

    masked_email = ''
    if email and '@' in email:
        parts = email.split('@')
        uname, domain = parts[0], parts[1]
        masked_name = uname[0] + ('*' * max(1, len(uname) - 2)) + (uname[-1] if len(uname) > 1 else '')
        masked_email = f"{masked_name}@{domain}"
    elif email:
        masked_email = email

    masked_phone = mask_phone_number(phone) if phone else ''

    if masked_phone and masked_email:
        channel_name = "Namba ya Simu (SMS) & Barua Pepe"
        target_display = f"{masked_phone} na {masked_email}"
        channel_icon = "fa-solid fa-mobile-screen-button text-success"
    elif masked_phone:
        channel_name = "Namba ya Simu (SMS)"
        target_display = masked_phone
        channel_icon = "fa-solid fa-mobile-screen-button text-success"
    else:
        channel_name = "Barua Pepe (Email)"
        target_display = masked_email
        channel_icon = "fa-regular fa-envelope text-info"

    return render(request, 'auth/verify_otp.html', {
        'masked_email': masked_email,
        'masked_phone': masked_phone,
        'target_display': target_display,
        'channel_name': channel_name,
        'channel_icon': channel_icon,
        'email': email,
        'phone': phone
    })


def google_login_view(request):
    """
    Initiates Google OAuth 2.0 Login / Sign-up flow.
    Supports pre-selecting Role, Phone number, and Admin Key from /register/ page.
    """
    role = request.GET.get('role', '').strip()
    phone = request.GET.get('phone', '').strip()
    action = request.GET.get('action', '').strip()
    admin_key = request.GET.get('admin_key', '').strip()

    if role:
        request.session['google_signup_role'] = role
    if phone:
        request.session['google_signup_phone'] = phone
    if action:
        request.session['google_action'] = action
    if admin_key:
        request.session['google_signup_admin_key'] = admin_key
    request.session.modified = True

    client_id = getattr(settings, 'GOOGLE_OAUTH_CLIENT_ID', '').strip()
    if client_id:
        redirect_uri = request.build_absolute_uri(reverse('google_callback'))
        google_params = {
            'client_id': client_id,
            'redirect_uri': redirect_uri,
            'response_type': 'code',
            'scope': 'openid email profile',
            'access_type': 'online',
            'prompt': 'select_account'
        }
        url = f"https://accounts.google.com/o/oauth2/v2/auth?{urllib.parse.urlencode(google_params)}"
        return redirect(url)
    else:
        test_email = request.GET.get('demo_email', 'baraka@vicoba.co.tz')
        return redirect(f"{reverse('google_callback')}?demo_login=1&email={urllib.parse.quote(test_email)}")


def google_callback_view(request):
    """
    Handles Google OAuth callback.
    - If user is an existing registered member: generates 6-digit OTP and redirects to /auth/verify/.
    - If user is new and NO role is pre-selected: redirects to /auth/google/complete-profile/.
    - If user is new and role is pre-selected: creates account, generates 6-digit OTP and redirects to /auth/verify/.
    """
    code = request.GET.get('code')
    demo_login = request.GET.get('demo_login')
    client_id = getattr(settings, 'GOOGLE_OAUTH_CLIENT_ID', '').strip()
    client_secret = getattr(settings, 'GOOGLE_OAUTH_CLIENT_SECRET', '').strip()

    email = None
    first_name = 'Google'
    last_name = 'User'

    if code and client_id and client_secret:
        try:
            token_url = "https://oauth2.googleapis.com/token"
            redirect_uri = request.build_absolute_uri(reverse('google_callback'))
            data = urllib.parse.urlencode({
                'code': code,
                'client_id': client_id,
                'client_secret': client_secret,
                'redirect_uri': redirect_uri,
                'grant_type': 'authorization_code'
            }).encode('utf-8')
            headers = {
                'Content-Type': 'application/x-www-form-urlencoded',
                'User-Agent': 'KobaFlow/2.0'
            }
            req = urllib.request.Request(token_url, data=data, headers=headers, method='POST')
            with urllib.request.urlopen(req) as response:
                token_data = json.loads(response.read().decode('utf-8'))
                access_token = token_data.get('access_token')

            if access_token:
                userinfo_url = "https://www.googleapis.com/oauth2/v2/userinfo"
                user_req = urllib.request.Request(
                    userinfo_url,
                    headers={
                        'Authorization': f'Bearer {access_token}',
                        'User-Agent': 'KobaFlow/2.0'
                    }
                )
                with urllib.request.urlopen(user_req) as u_resp:
                    profile = json.loads(u_resp.read().decode('utf-8'))
                    email = profile.get('email')
                    first_name = profile.get('given_name', 'Google')
                    last_name = profile.get('family_name', 'User')
        except Exception as e:
            messages.error(request, f"Hitilafu ya Google OAuth: {e}")
            return redirect('members:login')

    elif demo_login or not client_id:
        email = request.GET.get('email', 'baraka@vicoba.co.tz').strip()
        first_name = request.GET.get('first_name', 'Baraka')
        last_name = request.GET.get('last_name', 'Mwita')

    if not email:
        messages.error(request, "Imeshindikana kupata barua pepe kutoka Google. Tafadhali jaribu tena.")
        return redirect('members:login')

    # 1. Check if user already exists
    user = User.objects.filter(email__iexact=email).first()

    # 2. Check if this is an already-registered member -> Trigger Verification Code & redirect to /auth/verify/
    if user and hasattr(user, 'vicoba_profile') and user.vicoba_profile:
        otp_code = f"{random.randint(100000, 999999)}"
        expires_at = timezone.now() + timedelta(minutes=10)
        EmailVerificationCode.objects.filter(email__iexact=email, is_used=False).update(is_used=True)
        EmailVerificationCode.objects.create(
            email=email,
            user=user,
            code=otp_code,
            expires_at=expires_at
        )
        request.session['auth_otp_code'] = otp_code
        request.session['auth_otp_email'] = email
        request.session['auth_otp_user_id'] = user.id
        request.session['google_verified_user_id'] = user.id
        member_phone = user.vicoba_profile.phone_number if hasattr(user, 'vicoba_profile') and user.vicoba_profile else ''
        if member_phone:
            request.session['auth_otp_phone'] = member_phone
            send_otp_sms(member_phone, otp_code, user.first_name or user.username)
        request.session.modified = True

        send_styled_otp_email(email, otp_code, user.first_name or user.username)
        return redirect('verify_otp_page')

    # 3. New user or user without profile:
    # All public registrations via Google are assigned strictly as standard MEMBER.
    # Leadership roles (Katibu, Mweka Hazina) are assigned by Mwenyekiti inside the system.
    preselected_phone = request.session.get('google_signup_phone', '')

    if not user:
        base_username = email.split('@')[0].lower().replace('.', '_')
        username = base_username
        suffix = 1
        while User.objects.filter(username=username).exists():
            username = f"{base_username}_{suffix}"
            suffix += 1

        user = User.objects.create(
            username=username,
            email=email,
            first_name=first_name,
            last_name=last_name,
            is_staff=False,
            is_superuser=False
        )
        user.set_unusable_password()
        user.save()

    from datetime import date
    from apps.members.services import get_next_member_number
    member = getattr(user, 'vicoba_profile', None) or Member.objects.filter(user=user).first()
    if not member:
        next_member_number = get_next_member_number("VCB")
        member = Member.objects.create(
            user=user,
            member_number=next_member_number,
            first_name=first_name,
            last_name=last_name,
            phone_number=preselected_phone or '',
            role=Member.Role.MEMBER,
            date_joined=date.today(),
            status=Member.Status.ACTIVE
        )
    else:
        if preselected_phone and not member.phone_number:
            member.phone_number = preselected_phone
            member.save()

    request.session.pop('google_signup_role', None)
    request.session.pop('google_signup_phone', None)
    request.session.pop('google_signup_admin_key', None)
    request.session.pop('pending_google_user', None)

    # Generate 6-digit OTP code and redirect to /auth/verify/
    otp_code = f"{random.randint(100000, 999999)}"
    expires_at = timezone.now() + timedelta(minutes=10)
    EmailVerificationCode.objects.filter(email__iexact=email, is_used=False).update(is_used=True)
    clean_p = format_tanzania_phone(member.phone_number) if (member and member.phone_number) else ''
    EmailVerificationCode.objects.create(
        email=email,
        phone_number=clean_p,
        user=user,
        code=otp_code,
        expires_at=expires_at
    )
    request.session['auth_otp_code'] = otp_code
    request.session['auth_otp_email'] = email
    request.session['auth_otp_user_id'] = user.id
    if member and member.phone_number:
        request.session['auth_otp_phone'] = member.phone_number
        send_otp_sms(member.phone_number, otp_code, user.first_name or user.username)
    request.session.modified = True

    send_styled_otp_email(email, otp_code, user.first_name or user.username)
    return redirect('verify_otp_page')


def google_complete_profile_view(request):
    """
    Deprecated: Redirects directly to the main registration page.
    Users must select their role explicitly on /register/.
    """
    messages.info(request, "Tafadhali chagua wadhifa wako (Role) kwanza hapa kujiunga.")
    return redirect('register')


def google_one_tap_view(request):
    """
    AJAX endpoint for Google One Tap / GIS button credentials.
    """
    if request.method != 'POST':
        return JsonResponse({'success': False, 'message': 'Method not allowed.'}, status=405)

    credential = request.POST.get('credential', '').strip()
    email = request.POST.get('email', '').strip()

    if not email and credential:
        try:
            import base64
            payload_segment = credential.split('.')[1]
            padded = payload_segment + '=' * (4 - len(payload_segment) % 4)
            payload = json.loads(base64.b64decode(padded).decode('utf-8'))
            email = payload.get('email')
            first_name = payload.get('given_name', 'Google')
            last_name = payload.get('family_name', 'User')
        except Exception:
            pass

    if not email:
        return JsonResponse({'success': False, 'message': 'Haikuweza kuthibitisha akaunti ya Google.'})

    user = User.objects.filter(email__iexact=email).first()
    if not user:
        base_username = email.split('@')[0].lower().replace('.', '_')
        username = base_username
        suffix = 1
        while User.objects.filter(username=username).exists():
            username = f"{base_username}_{suffix}"
            suffix += 1
        user = User.objects.create(
            username=username,
            email=email,
            first_name=first_name if 'first_name' in locals() else 'Google',
            last_name=last_name if 'last_name' in locals() else 'User'
        )
        user.set_unusable_password()
        user.save()

    get_user_member_profile(user)
    login(request, user, backend='django.contrib.auth.backends.ModelBackend')
    request.session['just_logged_in_via_google'] = True

    redirect_url = '/'
    if hasattr(user, 'vicoba_profile') and user.vicoba_profile:
        role = user.vicoba_profile.role
        if role == Member.Role.MEMBER:
            redirect_url = '/my-account/'
        elif role == Member.Role.TREASURER:
            redirect_url = '/savings/treasury/'
        elif role == Member.Role.SECRETARY:
            redirect_url = '/loans/secretary/'
        elif role == Member.Role.CHAIRPERSON:
            redirect_url = '/'

    return JsonResponse({'success': True, 'redirect_url': redirect_url})


@login_required
def google_set_password_view(request):
    """
    Allows a user who logged in via Google to set a manual password
    so they can also log in manually using password on any phone or device.
    """
    if request.method == 'POST':
        new_password = request.POST.get('password', '').strip()
        confirm_password = request.POST.get('confirm_password', '').strip()

        if len(new_password) < 6:
            return JsonResponse({'success': False, 'message': 'Nenosiri lazima liwe na angalau herufi 6.'})
        if new_password != confirm_password:
            return JsonResponse({'success': False, 'message': 'Nenosiri na uthibitisho hayafanani.'})

        request.user.set_password(new_password)
        request.user.save()
        update_session_auth_hash(request, request.user)
        return JsonResponse({
            'success': True,
            'message': 'Nenosiri lako limewekwa kikamilifu! Sasa unaweza kuingia kwa nenosiri hili moja kwa moja.'
        })

    return JsonResponse({'success': False, 'message': 'Method not allowed.'}, status=405)



def register_view(request):
    """
    Ultra-modern Registration View with Actor Role Selection.
    Supports: Member, Treasurer, Secretary, Chairperson.
    Phone number is the primary required contact field.
    Email is optional (Hiari / Kama unayo) for users without email.
    Sends 6-digit OTP verification code via SMS (and email if provided).
    """
    if request.method == 'POST':
        first_name = request.POST.get('first_name', '').strip()
        last_name = request.POST.get('last_name', '').strip()
        phone_number = request.POST.get('phone_number', '').strip()
        email = request.POST.get('email', '').strip()
        username = request.POST.get('username', '').strip()
        national_id = request.POST.get('national_id', '').strip()
        password = request.POST.get('password', '').strip()
        confirm_password = request.POST.get('confirm_password', '').strip()
        role = request.POST.get('role', Member.Role.MEMBER).strip()

        context = {
            'first_name': first_name,
            'last_name': last_name,
            'username': username,
            'phone_number': phone_number,
            'email': email,
            'national_id': national_id,
            'selected_role': role,
        }

        # Validate required names
        if not first_name or not last_name:
            messages.error(request, "Tafadhali jaza Jina la Kwanza na Jina la Ukoo.")
            return render(request, 'auth/register.html', context)

        # Validate required phone number
        if not phone_number:
            messages.error(request, "Tafadhali weka Namba ya Simu. Ni ya lazima ili upokee kodi ya uthibitisho kwa SMS.")
            return render(request, 'auth/register.html', context)

        clean_p_digits = re.sub(r'\D', '', phone_number)
        if len(clean_p_digits) < 9:
            messages.error(request, "Namba ya simu si sahihi. Tafadhali weka namba kamili (Mfano: 07XXXXXXXX au +255 7XX XXX XXX).")
            return render(request, 'auth/register.html', context)

        # Check unique phone number
        from apps.members.services import is_phone_already_registered, is_email_already_registered
        if is_phone_already_registered(phone_number):
            messages.error(request, f"Hitilafu: Namba ya simu '{phone_number}' tayari imeshasajiliwa kwenye mfumo. Kila mwanachama lazima awe na namba yake ya kipekee. Tafadhali ingia au tumia namba nyingine.")
            return render(request, 'auth/register.html', context)

        # Validate password
        if not password or not confirm_password:
            messages.error(request, "Tafadhali weka na uthibitishe nenosiri lako.")
            return render(request, 'auth/register.html', context)

        if password != confirm_password:
            messages.error(request, "Nenosiri na Nenosiri la Kurudia hayafanani. Tafadhali sahihisha tena.")
            return render(request, 'auth/register.html', context)

        if len(password) < 6:
            messages.error(request, "Nenosiri lazima liwe na angalau herufi au tarakimu 6.")
            return render(request, 'auth/register.html', context)

        # Check unique email if entered
        if email:
            if is_email_already_registered(email):
                messages.error(request, f"Hitilafu: Barua pepe '{email}' tayari imeshasajiliwa. Tafadhali ingia au tumia barua pepe nyingine.")
                return render(request, 'auth/register.html', context)

        # Handle username: If omitted, auto-generate unique username from first name and phone
        if not username:
            clean_first = re.sub(r'[^a-zA-Z0-9]', '', first_name).lower() or 'mwanachama'
            last4 = clean_p_digits[-4:] if len(clean_p_digits) >= 4 else str(random.randint(1000, 9999))
            base_uname = f"{clean_first}_{last4}"
            uname = base_uname
            suffix_counter = 1
            while User.objects.filter(username=uname).exists():
                uname = f"{base_uname}_{suffix_counter}"
                suffix_counter += 1
            username = uname
        else:
            if User.objects.filter(username=username).exists():
                messages.error(request, f"Jina la mtumiaji '{username}' tayari limetumika. Chagua jingine au liache wazi ili litengenezwe kiotomatiki.")
                return render(request, 'auth/register.html', context)

        # Security: All self-registrations are strictly created as regular members (MEMBER)
        # Leadership roles (Katibu, Mweka Hazina, etc.) can only be assigned by Mwenyekiti inside the system.
        role = Member.Role.MEMBER
        is_staff = False
        is_superuser = False

        # Create auth user
        user = User.objects.create_user(
            username=username,
            email=email or "",
            password=password,
            first_name=first_name,
            last_name=last_name,
            is_staff=is_staff,
            is_superuser=is_superuser
        )

        # Generate a collision-free member number (e.g. VCB-001)
        from apps.members.services import get_next_member_number
        member_number = get_next_member_number("VCB")

        member = Member.objects.create(
            user=user,
            member_number=member_number,
            first_name=first_name,
            last_name=last_name,
            phone_number=phone_number,
            national_id_nida=national_id,
            date_joined=date.today(),
            role=role if role in Member.Role.values else Member.Role.MEMBER,
            status=Member.Status.ACTIVE
        )

        # In-App Welcome Notification
        create_system_notification(
            user=user,
            title="Karibu KobaFlow VICOBA! 🎉",
            message=f"Hongera {first_name}! Usajili wako umekamilika. Namba yako ya uanachama ni {member_number}. Akaunti yako ipo tayari.",
            notification_type=SystemNotification.NotificationType.SUCCESS,
            icon="fa-circle-check",
            link="/members/my-account/"
        )

        # Generate 6-digit OTP code for live verification via SMS & Email
        otp_code = f"{random.randint(100000, 999999)}"
        expires_at = timezone.now() + timedelta(minutes=10)

        clean_formatted_phone = format_tanzania_phone(phone_number) if phone_number else ""
        if email:
            EmailVerificationCode.objects.filter(email__iexact=email, is_used=False).update(is_used=True)
        if clean_formatted_phone:
            EmailVerificationCode.objects.filter(phone_number=clean_formatted_phone, is_used=False).update(is_used=True)

        EmailVerificationCode.objects.create(
            email=email or "",
            phone_number=clean_formatted_phone,
            user=user,
            code=otp_code,
            expires_at=expires_at
        )

        request.session['auth_otp_code'] = otp_code
        request.session['auth_otp_phone'] = phone_number
        request.session['auth_otp_email'] = email or ""
        request.session['auth_otp_user_id'] = user.id

        # Send live SMS verification code to user's phone via KilaKona
        if phone_number:
            send_otp_sms(phone_number, otp_code, first_name)

        # Send OTP via Email if provided
        if email:
            send_styled_otp_email(email, otp_code, first_name)

        request.session.modified = True
        return redirect('verify_otp_page')

    context = {}
    prefill_email = request.session.pop('google_prefill_email', None)
    prefill_fname = request.session.pop('google_prefill_first_name', None)
    prefill_lname = request.session.pop('google_prefill_last_name', None)
    if prefill_email:
        context['username'] = prefill_email
        context['first_name'] = prefill_fname or ''
        context['last_name'] = prefill_lname or ''
    return render(request, 'auth/register.html', context)


def logout_view(request):
    logout(request)
    messages.info(request, "Umetoka kwenye mfumo salama.")
    return redirect('/login/')


@login_required(login_url='/login/')
def member_portal_view(request):
    """
    Dedicated Member Portal ('Akaunti Yangu'):
    - Personal share portfolio & value
    - Savings deposits & welfare contributions
    - Active loan status, balance, and repayment schedule
    - Personal Data Science Credit Score (0-100)
    - Interactive Loan Application Form (with 3x shares calculation rule)
    """
    user = request.user
    member = get_user_member_profile(user)

    # Handle Loan Application Submission
    if request.method == 'POST' and request.POST.get('action') == 'apply_loan':
        try:
            amount = Decimal(request.POST.get('principal_amount', '0'))
            duration = int(request.POST.get('duration_months', '3'))
            purpose = request.POST.get('purpose', '').strip()
            guarantor_1_id = request.POST.get('guarantor_1')
            guarantor_2_id = request.POST.get('guarantor_2')

            # Calculate total shares value
            shares_val = SharePurchase.objects.filter(member=member).aggregate(
                total=Sum('total_amount')
            )['total'] or Decimal('0.00')

            max_limit = shares_val * Decimal('3.0')

            if amount <= 0:
                messages.error(request, "Kiasi cha mkopo lazima kiwe zaidi ya 0.")
            elif max_limit <= 0:
                messages.error(request, "Huna hisa za kutosha za kukopea! Kanuni za VICOBA zinaruhusu kukopa hadi mara 3 ya thamani ya hisa ulizonazo (Kikomo chako kwa sasa ni TZS 0). Tafadhali nunua hisa kwanza kupitia Dawati la Mweka Hazina au Lango la Hazina.")
            elif amount > max_limit:
                messages.error(request, f"Huwezi kuomba zaidi ya mara 3 ya hisa zako! Thamani ya hisa zako ni TZS {shares_val:,.0f}, hivyo kiwango chako cha juu ni TZS {max_limit:,.0f}.")
            elif not guarantor_1_id or not guarantor_2_id:
                messages.error(request, "Lazima uchague wadhamini wawili (2) wenye hisa za kutosha.")
            elif guarantor_1_id == guarantor_2_id:
                messages.error(request, "Wadhamini wawili lazima wawe watu tofauti.")
            else:
                g1 = Member.objects.get(id=guarantor_1_id)
                g2 = Member.objects.get(id=guarantor_2_id)

                loan_count = Loan.objects.count() + 1
                loan_code = f"LN-2026-{loan_count:03d}"

                new_loan = Loan.objects.create(
                    member=member,
                    loan_code=loan_code,
                    principal_amount=amount,
                    interest_rate_percent=Decimal('10.00'),
                    duration_months=duration,
                    purpose=purpose or "Upanuzi wa Biashara",
                    status=Loan.Status.PENDING
                )

                # Pledge half to each guarantor
                half_amount = (amount / Decimal('2.0')).quantize(Decimal('0.01'))
                LoanGuarantor.objects.create(loan=new_loan, guarantor=g1, amount_guaranteed=half_amount)
                LoanGuarantor.objects.create(loan=new_loan, guarantor=g2, amount_guaranteed=half_amount)

                # Real-time System Notifications across all affected parties
                notify_member(
                    member,
                    title=f"Ombi Lako la Mkopo ({loan_code})",
                    message=f"Ombi lako la mkopo {loan_code} wa TZS {amount:,.0f} ({duration} miezi) limewasilishwa kikamilifu na linasubiri idhini ya uongozi.",
                    notification_type=SystemNotification.NotificationType.INFO,
                    icon="fa-hourglass-half",
                    link="/members/my-loans/"
                )
                notify_member(
                    g1,
                    title=f"Ombi la Udhamini: {member.full_name}",
                    message=f"Mwanachama {member.full_name} amekuomba udhamini wa TZS {half_amount:,.0f} kwenye mkopo {loan_code}. Bofya kuthibitisha.",
                    notification_type=SystemNotification.NotificationType.WARNING,
                    icon="fa-handshake",
                    link="/members/my-guarantees/"
                )
                notify_member(
                    g2,
                    title=f"Ombi la Udhamini: {member.full_name}",
                    message=f"Mwanachama {member.full_name} amekuomba udhamini wa TZS {half_amount:,.0f} kwenye mkopo {loan_code}. Bofya kuthibitisha.",
                    notification_type=SystemNotification.NotificationType.WARNING,
                    icon="fa-handshake",
                    link="/members/my-guarantees/"
                )
                notify_role(
                    Member.Role.SECRETARY,
                    title=f"Ombi Jipya la Mkopo: {loan_code}",
                    message=f"Mwanachama {member.full_name} ameomba mkopo wa TZS {amount:,.0f} ({duration} miezi). Bofya kupitia na kuidhinisha.",
                    notification_type=SystemNotification.NotificationType.WARNING,
                    icon="fa-scale-balanced",
                    link="/loans/secretary/"
                )
                notify_role(
                    Member.Role.CHAIRPERSON,
                    title=f"Ombi Jipya la Mkopo: {loan_code}",
                    message=f"Mwanachama {member.full_name} ameomba mkopo wa TZS {amount:,.0f} ({duration} miezi). Bofya kupitia na kuidhinisha.",
                    notification_type=SystemNotification.NotificationType.WARNING,
                    icon="fa-scale-balanced",
                    link="/loans/applications/"
                )

                messages.success(request, f"Ombi lako la mkopo {loan_code} (TZS {amount:,.0f}) limewasilishwa kwa Katibu na Mwenyekiti!")
                return redirect('members:my_account')
        except Exception as e:
            messages.error(request, f"Hitilafu wakati wa kuwasilisha mkopo: {e}")

    # Handle Member Direct Fine Payment / Report
    if request.method == 'POST' and request.POST.get('action') in ['pay_fine', 'report_fine']:
        try:
            fine_id = request.POST.get('fine_id')
            payment_method = request.POST.get('payment_method', PaymentMethod.MPESA)
            reference_code = request.POST.get('reference_code', '').strip()
            fine = get_object_or_404(FinePenalty, id=fine_id, member=member)
            fine.is_paid = True
            fine.payment_date = date.today()
            fine.payment_method = payment_method
            fine.reference_code = reference_code
            fine.save()

            notify_member(
                member,
                title="✅ Malipo ya Faini Yamethibitishwa",
                message=f"Malipo ya faini yako ya TZS {fine.amount:,.0f} ({fine.get_category_display()}) kupitia {payment_method} yamepokelewa na kuingizwa kwenye mfumo.",
                notification_type=SystemNotification.NotificationType.SUCCESS,
                icon="fa-receipt",
                link="/members/my-fines/"
            )
            notify_role(
                Member.Role.TREASURER,
                title="🪙 Malipo ya Faini Yamewasilishwa",
                message=f"Mwanachama {member.full_name} amelipa faini ya TZS {fine.amount:,.0f} ({fine.get_category_display()}) kupitia {payment_method} (Kumb: {reference_code or 'Taslimu'}).",
                notification_type=SystemNotification.NotificationType.SUCCESS,
                icon="fa-receipt",
                link="/savings/treasury/"
            )
            notify_role(
                Member.Role.SECRETARY,
                title="📋 Malipo ya Faini Yamewasilishwa",
                message=f"Mwanachama {member.full_name} amelipa faini ya TZS {fine.amount:,.0f} ({fine.get_category_display()}) kupitia {payment_method} (Kumb: {reference_code or 'Taslimu'}).",
                notification_type=SystemNotification.NotificationType.INFO,
                icon="fa-receipt",
                link="/loans/secretary/"
            )
            notify_role(
                Member.Role.CHAIRPERSON,
                title="📋 Malipo ya Faini Yamewasilishwa",
                message=f"Mwanachama {member.full_name} amelipa faini ya TZS {fine.amount:,.0f} ({fine.get_category_display()}) kupitia {payment_method} (Kumb: {reference_code or 'Taslimu'}).",
                notification_type=SystemNotification.NotificationType.INFO,
                icon="fa-receipt",
                link="/loans/secretary/"
            )
            messages.success(request, f"Malipo ya faini ya TZS {fine.amount:,.0f} kupitia {payment_method} yamethibitishwa kikamilifu!")
            return redirect('members:my_account')
        except Exception as e:
            messages.error(request, f"Hitilafu wakati wa kuthibitisha faini: {e}")

    # Calculate Member Personal Metrics
    shares_qs = SharePurchase.objects.filter(member=member)
    total_shares_count = shares_qs.aggregate(total=Sum('shares_count'))['total'] or 0
    total_shares_val = shares_qs.aggregate(total=Sum('total_amount'))['total'] or Decimal('0.00')

    savings_qs = SavingsDeposit.objects.filter(member=member)
    total_savings_val = savings_qs.aggregate(total=Sum('amount'))['total'] or Decimal('0.00')

    social_qs = SocialFundContribution.objects.filter(member=member)
    total_social_val = social_qs.aggregate(total=Sum('amount'))['total'] or Decimal('0.00')

    loans_qs = Loan.objects.filter(member=member)
    active_loan = loans_qs.filter(status__in=[Loan.Status.DISBURSED, Loan.Status.APPROVED, Loan.Status.PENDING]).first()

    credit_score_data = VicobaAnalyticsService.calculate_member_credit_score(member)
    max_borrowing_capacity = total_shares_val * Decimal('3.0')

    guaranteed_by_me = LoanGuarantor.objects.filter(guarantor=member).select_related('loan', 'loan__member')
    other_members = Member.objects.exclude(id=member.id).filter(status=Member.Status.ACTIVE)

    # === NOTIFICATION SYSTEM for Mwanachama ===
    notifications = []
    if active_loan:
        if active_loan.status == Loan.Status.PENDING:
            notifications.append({
                'type': 'info',
                'icon': 'fa-hourglass-half',
                'msg': f'Ombi lako la mkopo {active_loan.loan_code} (TZS {active_loan.principal_amount:,.0f}) linasubiri idhini ya Katibu.'
            })
        elif active_loan.status == Loan.Status.DISBURSED:
            if active_loan.disbursement_date and active_loan.disbursement_date == date.today():
                notifications.append({
                    'type': 'success',
                    'icon': 'fa-check-circle',
                    'msg': f'Hongera! Mkopo wako {active_loan.loan_code} wa TZS {active_loan.principal_amount:,.0f} umetolewa leo!'
                })
            remaining = getattr(active_loan, 'remaining_balance', None)
            if remaining and remaining > 0:
                notifications.append({
                    'type': 'warning',
                    'icon': 'fa-money-bill-wave',
                    'msg': f'Una deni la TZS {remaining:,.0f} kwenye mkopo {active_loan.loan_code} — kumbuka kulipa kwa wakati.'
                })

    fines_qs = FinePenalty.objects.filter(member=member).order_by('-fine_date', '-created_at')
    unpaid_fines = fines_qs.filter(is_paid=False)
    paid_fines = fines_qs.filter(is_paid=True)
    total_fines_unpaid = unpaid_fines.aggregate(t=Sum('amount'))['t'] or Decimal('0.00')
    total_fines_paid = paid_fines.aggregate(t=Sum('amount'))['t'] or Decimal('0.00')

    context = {
        'member': member,
        'total_shares_count': total_shares_count,
        'total_shares_val': total_shares_val,
        'total_savings_val': total_savings_val,
        'total_social_val': total_social_val,
        'active_loan': active_loan,
        'my_loans': loans_qs[:5],
        'credit_score_data': credit_score_data,
        'max_borrowing_capacity': max_borrowing_capacity,
        'guaranteed_by_me': guaranteed_by_me,
        'other_members': other_members,
        'recent_shares': shares_qs[:5],
        'recent_savings': savings_qs[:5],
        'fines_list': fines_qs[:5],
        'unpaid_fines': unpaid_fines,
        'total_fines_unpaid': total_fines_unpaid,
        'total_fines_paid': total_fines_paid,
        'payment_methods': PaymentMethod.choices,
        'active_tab': 'my_account',
        'portal_alerts': notifications,
    }
    return render(request, 'members/member_portal.html', context)


@login_required(login_url='/login/')
def settings_view(request):
    """
    Universal Settings & Profile Management View for all actors.
    Guarantees strict per-actor profile and palette color isolation.
    """
    user = request.user
    member = get_user_member_profile(user)

    if request.method == 'POST':
        action = request.POST.get('action')

        # 1. Update Profile Info & Picture
        if action == 'update_profile':
            first_name = request.POST.get('first_name', '').strip()
            last_name = request.POST.get('last_name', '').strip()
            phone_number = request.POST.get('phone_number', '').strip()
            national_id = request.POST.get('national_id', '').strip()
            bio = request.POST.get('bio', '').strip()

            if member and phone_number:
                from apps.members.services import is_phone_already_registered
                if is_phone_already_registered(phone_number, exclude_member_id=member.id):
                    messages.error(request, f"Hitilafu: Namba ya simu '{phone_number}' tayari inatumiwa na mwanachama mwingine.")
                    return redirect('members:settings')

            if first_name:
                user.first_name = first_name
                if member: member.first_name = first_name
            if last_name:
                user.last_name = last_name
                if member: member.last_name = last_name
            user.save()

            if member:
                if phone_number:
                    member.phone_number = phone_number
                if national_id:
                    member.national_id_nida = national_id
                member.bio = bio

                # Handle Profile Picture Upload
                if 'profile_picture' in request.FILES:
                    member.profile_picture = request.FILES['profile_picture']

                member.save()
            messages.success(request, "Wasifu wako na picha vimesasishwa kwa mafanikio!")
            return redirect('members:settings')

        # 2. Remove Profile Picture
        elif action == 'remove_picture':
            if member and member.profile_picture:
                member.profile_picture.delete(save=True)
                messages.warning(request, "Picha ya wasifu imeondolewa.")
            return redirect('members:settings')

        # 3. Change Password
        elif action == 'change_password':
            old_password = request.POST.get('old_password', '').strip()
            new_password = request.POST.get('new_password', '').strip()
            confirm_new_password = request.POST.get('confirm_new_password', '').strip()

            if not user.check_password(old_password):
                messages.error(request, "Nenosiri la sasa si sahihi.")
            elif len(new_password) < 6:
                messages.error(request, "Nenosiri jipya lazima liwe na angalau tarakimu 6.")
            elif new_password != confirm_new_password:
                messages.error(request, "Nenosiri jipya na marudio hayafanani.")
            else:
                user.set_password(new_password)
                user.save()
                update_session_auth_hash(request, user)
                messages.success(request, "Nenosiri lako limebadilishwa kwa mafanikio!")
            return redirect('members:settings')

        # 4. Update Color Palette & System Theme (Isolated strictly to this user's profile)
        elif action == 'update_palette':
            primary_color = request.POST.get('primary_color', '#38bdf8').strip()
            secondary_color = request.POST.get('secondary_color', '#6366f1').strip()
            palette_name = request.POST.get('palette_name', 'cyber_cyan').strip()

            if member:
                member.custom_primary_color = primary_color
                member.custom_secondary_color = secondary_color
                member.custom_palette_name = palette_name
                member.save()

            messages.success(request, "Rangi zako za mfumo zimehifadhiwa kwa mafanikio!")
            return redirect('members:settings')

    is_admin_or_chairperson = user.is_superuser or (member and member.role == Member.Role.CHAIRPERSON)
    all_other_members = []
    if is_admin_or_chairperson:
        all_other_members = Member.objects.exclude(user=user).select_related('user').order_by('member_number')

    has_usable_password = user.has_usable_password()
    is_google_account = not has_usable_password

    context = {
        'member': member,
        'active_tab': 'settings',
        'is_admin_or_chairperson': is_admin_or_chairperson,
        'all_other_members': all_other_members,
        'has_usable_password': has_usable_password,
        'is_google_account': is_google_account,
    }
    return render(request, 'members/settings.html', context)


@login_required(login_url='/login/')
def purge_my_account_view(request):
    """
    Allows the logged-in user to permanently delete / purge their own account.
    Cleans up transactions, loan commitments, member profile, and User record.
    Seamlessly handles both traditional password accounts and Google OAuth accounts.
    """
    if request.method != 'POST':
        return JsonResponse({'success': False, 'message': 'Method not allowed.'}, status=405)

    user = request.user
    confirmation = request.POST.get('confirmation', '').strip()

    if not confirmation:
        return JsonResponse({
            'success': False,
            'message': 'Tafadhali weka uthibitisho wa kufuta (andika FUTA au nenosiri lako).'
        })

    is_google_account = not user.has_usable_password()
    is_valid = False

    # 1. Universal Keywords for all account types
    if confirmation.upper() in ['FUTA', 'DELETE', 'CONFIRM', 'NDIO']:
        is_valid = True
    # 2. Email or Username matching (ideal for Google accounts)
    elif user.email and confirmation.lower() == user.email.lower():
        is_valid = True
    elif user.username and confirmation.lower() == user.username.lower():
        is_valid = True
    # 3. Traditional account password check
    elif user.has_usable_password() and user.check_password(confirmation):
        is_valid = True
    # 4. Google OAuth accounts: since Google users have no internal KobaFlow password,
    # any deliberate non-empty confirmation entered by the authenticated user in the modal is accepted.
    elif is_google_account and len(confirmation) >= 1:
        is_valid = True

    if not is_valid:
        return JsonResponse({
            'success': False,
            'message': 'Nenosiri au neno la uthibitisho si sahihi. Akaunti haijafutwa.'
        })

    # Execute complete purge
    member = getattr(user, 'vicoba_profile', None) or Member.objects.filter(user=user).first()
    if member:
        LoanGuarantor.objects.filter(guarantor=member).delete()
        for loan in Loan.objects.filter(member=member):
            LoanRepayment.objects.filter(loan=loan).delete()
            LoanGuarantor.objects.filter(loan=loan).delete()
            loan.delete()
        SharePurchase.objects.filter(member=member).delete()
        SavingsDeposit.objects.filter(member=member).delete()
        SocialFundContribution.objects.filter(member=member).delete()
        member.delete()

    EmailVerificationCode.objects.filter(user=user).delete()
    SystemNotification.objects.filter(user=user).delete()

    try:
        logout(request)
    except Exception:
        pass
    user.delete()

    return JsonResponse({
        'success': True,
        'message': 'Akaunti yako imefutwa kikamilifu kutoka kwenye mfumo wa KobaFlow.',
        'redirect_url': '/login/'
    })


@login_required(login_url='/login/')
def admin_purge_member_view(request):
    """
    Executive endpoint: Allows Chairperson / Superuser to purge another member's account.
    Requires Admin Master Key ('KOBAFLOW-ADMIN-2026') or Chairperson's password / credentials.
    """
    if request.method != 'POST':
        return JsonResponse({'success': False, 'message': 'Method not allowed.'}, status=405)

    admin_user = request.user
    admin_member = getattr(admin_user, 'vicoba_profile', None)
    is_chairperson = admin_user.is_superuser or (admin_member and admin_member.role == Member.Role.CHAIRPERSON)

    if not is_chairperson:
        return JsonResponse({
            'success': False,
            'message': '🚫 ZUIO LA USALAMA: Huna mamlaka ya Msimamizi Mkuu kufanya operesheni hii.'
        }, status=403)

    admin_key = request.POST.get('admin_key', '').strip()
    target_member_id = request.POST.get('member_id', '').strip()

    key_valid = (admin_key == 'KOBAFLOW-ADMIN-2026')
    if not key_valid and admin_user.has_usable_password():
        key_valid = admin_user.check_password(admin_key)
    elif not key_valid and not admin_user.has_usable_password():
        # Admin logged in via Google: accept FUTA or admin email
        if admin_key.upper() in ['FUTA', 'DELETE'] or (admin_user.email and admin_key.lower() == admin_user.email.lower()):
            key_valid = True

    if not key_valid:
        return JsonResponse({
            'success': False,
            'message': '🚫 Ufunguo wa Usalama wa Admin (Master Key) au Nenosiri si sahihi!'
        })

    if not target_member_id:
        return JsonResponse({'success': False, 'message': 'Tafadhali chagua mwanachama wa kufuta.'})

    target_member = Member.objects.filter(id=target_member_id).first()
    if not target_member:
        return JsonResponse({'success': False, 'message': 'Mwanachama huyo hakupatikana kwenye mfumo.'})

    # Protect Chairperson: only an Admin with the actual Master Key can purge a Chairperson
    is_target_chairperson = (target_member.role == Member.Role.CHAIRPERSON) or (target_member.user and target_member.user.is_superuser)
    if is_target_chairperson and admin_key != 'KOBAFLOW-ADMIN-2026':
        return JsonResponse({
            'success': False,
            'message': '🚫 ZUIO KIKUU LA USALAMA: Kufuta akaunti ya Mwenyekiti/Msimamizi Mkuu inahitaji Admin Master Key (KOBAFLOW-ADMIN-2026) pekee!'
        })

    if target_member.user and target_member.user == admin_user:
        return JsonResponse({
            'success': False,
            'message': 'Huwezi kufuta akaunti yako mwenyewe kupitia sehemu hii. Tumia kitufe cha "Futa Akaunti Yangu".'
        })

    member_name = target_member.full_name
    member_number = target_member.member_number
    target_user = target_member.user

    # Execute purge
    LoanGuarantor.objects.filter(guarantor=target_member).delete()
    for loan in Loan.objects.filter(member=target_member):
        LoanRepayment.objects.filter(loan=loan).delete()
        LoanGuarantor.objects.filter(loan=loan).delete()
        loan.delete()
    SharePurchase.objects.filter(member=target_member).delete()
    SavingsDeposit.objects.filter(member=target_member).delete()
    SocialFundContribution.objects.filter(member=target_member).delete()

    target_member.delete()

    if target_user:
        EmailVerificationCode.objects.filter(user=target_user).delete()
        SystemNotification.objects.filter(user=target_user).delete()
        target_user.delete()

    return JsonResponse({
        'success': True,
        'message': f"Akaunti ya mwanachama {member_name} ({member_number}) imefutwa kikamilifu kwenye mfumo."
    })


@login_required(login_url='/login/')
def my_shares_view(request):
    """Dedicated Shares Portfolio Page for Member."""
    user = request.user
    member = get_user_member_profile(user)

    shares_qs = SharePurchase.objects.filter(member=member).order_by('-purchase_date')
    total_shares_count = shares_qs.aggregate(total=Sum('shares_count'))['total'] or 0
    total_shares_val = shares_qs.aggregate(total=Sum('total_amount'))['total'] or Decimal('0.00')

    # Projected Dividend (10% flat rate estimation)
    projected_dividend = (total_shares_val * Decimal('0.10')).quantize(Decimal('0.01'))

    context = {
        'member': member,
        'shares_list': shares_qs,
        'total_shares_count': total_shares_count,
        'total_shares_val': total_shares_val,
        'projected_dividend': projected_dividend,
        'active_tab': 'my_shares',
    }
    return render(request, 'members/my_shares.html', context)


@login_required(login_url='/login/')
def my_savings_view(request):
    """Dedicated Savings & Welfare Deposits Page for Member."""
    user = request.user
    member = get_user_member_profile(user)

    savings_qs = SavingsDeposit.objects.filter(member=member).order_by('-deposit_date')
    total_savings_val = savings_qs.aggregate(total=Sum('amount'))['total'] or Decimal('0.00')

    social_qs = SocialFundContribution.objects.filter(member=member).order_by('-contribution_date')
    total_social_val = social_qs.aggregate(total=Sum('amount'))['total'] or Decimal('0.00')

    context = {
        'member': member,
        'savings_list': savings_qs,
        'total_savings_val': total_savings_val,
        'social_list': social_qs,
        'total_social_val': total_social_val,
        'active_tab': 'my_savings',
    }
    return render(request, 'members/my_savings.html', context)


@login_required(login_url='/login/')
def my_loans_view(request):
    """Dedicated Loans History & Application Page for Member."""
    user = request.user
    member = get_user_member_profile(user)

    # Handle Loan Application from this dedicated page
    if request.method == 'POST' and request.POST.get('action') == 'apply_loan':
        try:
            amount = Decimal(request.POST.get('principal_amount', '0'))
            duration = int(request.POST.get('duration_months', '3'))
            purpose = request.POST.get('purpose', '').strip()
            guarantor_1_id = request.POST.get('guarantor_1')
            guarantor_2_id = request.POST.get('guarantor_2')

            shares_val = SharePurchase.objects.filter(member=member).aggregate(
                total=Sum('total_amount')
            )['total'] or Decimal('0.00')
            max_limit = shares_val * Decimal('3.0')

            if amount <= 0:
                messages.error(request, "Kiasi cha mkopo lazima kiwe zaidi ya 0.")
            elif max_limit <= 0:
                messages.error(request, "Huna hisa za kutosha za kukopea! Kanuni za VICOBA zinaruhusu kukopa hadi mara 3 ya thamani ya hisa ulizonazo (Kikomo chako kwa sasa ni TZS 0). Tafadhali nunua hisa kwanza kupitia Dawati la Mweka Hazina au Lango la Hazina.")
            elif amount > max_limit:
                messages.error(request, f"Huwezi kuomba zaidi ya mara 3 ya hisa zako! Thamani ya hisa zako ni TZS {shares_val:,.0f}, hivyo kiwango chako cha juu ni TZS {max_limit:,.0f}.")
            elif not guarantor_1_id or not guarantor_2_id:
                messages.error(request, "Lazima uchague wadhamini wawili (2) wenye hisa za kutosha.")
            elif guarantor_1_id == guarantor_2_id:
                messages.error(request, "Wadhamini wawili lazima wawe watu tofauti.")
            else:
                g1 = Member.objects.get(id=guarantor_1_id)
                g2 = Member.objects.get(id=guarantor_2_id)
                loan_count = Loan.objects.count() + 1
                loan_code = f"LN-2026-{loan_count:03d}"

                new_loan = Loan.objects.create(
                    member=member,
                    loan_code=loan_code,
                    principal_amount=amount,
                    interest_rate_percent=Decimal('10.00'),
                    duration_months=duration,
                    purpose=purpose or "Upanuzi wa Biashara",
                    status=Loan.Status.PENDING
                )
                half_amount = (amount / Decimal('2.0')).quantize(Decimal('0.01'))
                LoanGuarantor.objects.create(loan=new_loan, guarantor=g1, amount_guaranteed=half_amount)
                LoanGuarantor.objects.create(loan=new_loan, guarantor=g2, amount_guaranteed=half_amount)

                # Real-time System Notifications across all affected parties
                notify_member(
                    member,
                    title=f"Ombi Lako la Mkopo ({loan_code})",
                    message=f"Ombi lako la mkopo {loan_code} wa TZS {amount:,.0f} ({duration} miezi) limewasilishwa kikamilifu na linasubiri idhini ya uongozi.",
                    notification_type=SystemNotification.NotificationType.INFO,
                    icon="fa-hourglass-half",
                    link="/members/my-loans/"
                )
                notify_member(
                    g1,
                    title=f"Ombi la Udhamini: {member.full_name}",
                    message=f"Mwanachama {member.full_name} amekuomba udhamini wa TZS {half_amount:,.0f} kwenye mkopo {loan_code}. Bofya kuthibitisha.",
                    notification_type=SystemNotification.NotificationType.WARNING,
                    icon="fa-handshake",
                    link="/members/my-guarantees/"
                )
                notify_member(
                    g2,
                    title=f"Ombi la Udhamini: {member.full_name}",
                    message=f"Mwanachama {member.full_name} amekuomba udhamini wa TZS {half_amount:,.0f} kwenye mkopo {loan_code}. Bofya kuthibitisha.",
                    notification_type=SystemNotification.NotificationType.WARNING,
                    icon="fa-handshake",
                    link="/members/my-guarantees/"
                )
                notify_role(
                    Member.Role.SECRETARY,
                    title=f"Ombi Jipya la Mkopo: {loan_code}",
                    message=f"Mwanachama {member.full_name} ameomba mkopo wa TZS {amount:,.0f} ({duration} miezi). Bofya kupitia na kuidhinisha.",
                    notification_type=SystemNotification.NotificationType.WARNING,
                    icon="fa-scale-balanced",
                    link="/loans/secretary/"
                )
                notify_role(
                    Member.Role.CHAIRPERSON,
                    title=f"Ombi Jipya la Mkopo: {loan_code}",
                    message=f"Mwanachama {member.full_name} ameomba mkopo wa TZS {amount:,.0f} ({duration} miezi). Bofya kupitia na kuidhinisha.",
                    notification_type=SystemNotification.NotificationType.WARNING,
                    icon="fa-scale-balanced",
                    link="/loans/applications/"
                )

                messages.success(request, f"Ombi lako la mkopo {loan_code} (TZS {amount:,.0f}) limewasilishwa kwa Katibu na Mwenyekiti!")
                return redirect('members:my_loans')
        except Exception as e:
            messages.error(request, f"Hitilafu wakati wa kuwasilisha mkopo: {e}")

    # Handle Member Direct Fine Payment / Report
    if request.method == 'POST' and request.POST.get('action') in ['pay_fine', 'report_fine']:
        try:
            fine_id = request.POST.get('fine_id')
            payment_method = request.POST.get('payment_method', PaymentMethod.MPESA)
            reference_code = request.POST.get('reference_code', '').strip()
            fine = get_object_or_404(FinePenalty, id=fine_id, member=member)
            fine.is_paid = True
            fine.payment_date = date.today()
            fine.payment_method = payment_method
            fine.reference_code = reference_code
            fine.save()

            notify_member(
                member,
                title="✅ Malipo ya Faini Yamethibitishwa",
                message=f"Malipo ya faini yako ya TZS {fine.amount:,.0f} ({fine.get_category_display()}) kupitia {payment_method} yamepokelewa na kuingizwa kwenye mfumo.",
                notification_type=SystemNotification.NotificationType.SUCCESS,
                icon="fa-receipt",
                link="/members/my-fines/"
            )
            notify_role(
                Member.Role.TREASURER,
                title="🪙 Malipo ya Faini Yamewasilishwa",
                message=f"Mwanachama {member.full_name} amelipa faini ya TZS {fine.amount:,.0f} ({fine.get_category_display()}) kupitia {payment_method} (Kumb: {reference_code or 'Taslimu'}).",
                notification_type=SystemNotification.NotificationType.SUCCESS,
                icon="fa-receipt",
                link="/savings/treasury/"
            )
            notify_role(
                Member.Role.SECRETARY,
                title="📋 Malipo ya Faini Yamewasilishwa",
                message=f"Mwanachama {member.full_name} amelipa faini ya TZS {fine.amount:,.0f} ({fine.get_category_display()}) kupitia {payment_method} (Kumb: {reference_code or 'Taslimu'}).",
                notification_type=SystemNotification.NotificationType.INFO,
                icon="fa-receipt",
                link="/loans/secretary/"
            )
            notify_role(
                Member.Role.CHAIRPERSON,
                title="📋 Malipo ya Faini Yamewasilishwa",
                message=f"Mwanachama {member.full_name} amelipa faini ya TZS {fine.amount:,.0f} ({fine.get_category_display()}) kupitia {payment_method} (Kumb: {reference_code or 'Taslimu'}).",
                notification_type=SystemNotification.NotificationType.INFO,
                icon="fa-receipt",
                link="/loans/secretary/"
            )
            messages.success(request, f"Malipo ya faini ya TZS {fine.amount:,.0f} kupitia {payment_method} yamethibitishwa kikamilifu!")
            return redirect('members:my_account')
        except Exception as e:
            messages.error(request, f"Hitilafu wakati wa kuthibitisha faini: {e}")

    loans_qs = Loan.objects.filter(member=member).order_by('-application_date')
    shares_val = SharePurchase.objects.filter(member=member).aggregate(total=Sum('total_amount'))['total'] or Decimal('0.00')
    max_borrowing_capacity = shares_val * Decimal('3.0')
    other_members = Member.objects.exclude(id=member.id).filter(status=Member.Status.ACTIVE)

    context = {
        'member': member,
        'loans_list': loans_qs,
        'max_borrowing_capacity': max_borrowing_capacity,
        'other_members': other_members,
        'active_tab': 'my_loans',
    }
    return render(request, 'members/my_loans.html', context)


@login_required(login_url='/login/')
def my_guarantees_view(request):
    """Dedicated Udhamini Wangu Page for Member."""
    user = request.user
    member = get_user_member_profile(user)

    guaranteed_by_me = LoanGuarantor.objects.filter(guarantor=member).select_related('loan', 'loan__member')
    total_guaranteed = guaranteed_by_me.aggregate(total=Sum('amount_guaranteed'))['total'] or Decimal('0.00')

    context = {
        'member': member,
        'guaranteed_list': guaranteed_by_me,
        'total_guaranteed': total_guaranteed,
        'active_tab': 'my_guarantees',
    }
    return render(request, 'members/my_guarantees.html', context)


@login_required(login_url='/login/')
def mark_notification_read_view(request, notif_id):
    """
    Marks a single notification as read and redirects user directly to its target link.
    Supports both standard clicks and AJAX calls.
    """
    notif = mark_notification_as_read(notif_id, request.user)
    unread_count = SystemNotification.objects.filter(user=request.user, is_read=False).count()

    if request.headers.get('x-requested-with') == 'XMLHttpRequest' or request.GET.get('format') == 'json':
        return JsonResponse({
            'status': 'success',
            'unread_count': unread_count,
            'link': notif.link if notif else ''
        })

    if notif and notif.link:
        return redirect(notif.link)
    return redirect(request.META.get('HTTP_REFERER', 'analytics:dashboard'))


@login_required(login_url='/login/')
def mark_all_notifications_read_view(request):
    """
    Marks all notifications for the current user as read.
    Supports both POST and GET via AJAX / fetch.
    """
    mark_all_notifications_as_read(request.user)

    if request.headers.get('x-requested-with') == 'XMLHttpRequest' or request.GET.get('format') == 'json' or request.method in ['POST', 'GET']:
        return JsonResponse({'status': 'success', 'unread_count': 0})

    messages.success(request, "Arifa zote zimewekwa kama zimesomwa.")
    return redirect(request.META.get('HTTP_REFERER', 'analytics:dashboard'))


@login_required(login_url='/login/')
def delete_single_notification_view(request, notif_id):
    """
    Deletes a single notification for the current authenticated user.
    """
    try:
        notif = SystemNotification.objects.get(id=notif_id, user=request.user)
        notif.delete()
    except SystemNotification.DoesNotExist:
        pass

    unread_count = SystemNotification.objects.filter(user=request.user, is_read=False).count()
    total_count = SystemNotification.objects.filter(user=request.user).count()

    if request.headers.get('x-requested-with') == 'XMLHttpRequest' or request.GET.get('format') == 'json' or request.method in ['POST', 'GET']:
        return JsonResponse({'status': 'success', 'unread_count': unread_count, 'total_count': total_count})

    return redirect(request.META.get('HTTP_REFERER', 'analytics:dashboard'))


@login_required(login_url='/login/')
def clear_all_notifications_view(request):
    """
    Permanently deletes all notifications for the current authenticated user.
    """
    if request.user.is_authenticated:
        SystemNotification.objects.filter(user=request.user).delete()

    if request.headers.get('x-requested-with') == 'XMLHttpRequest' or request.GET.get('format') == 'json' or request.method in ['POST', 'GET']:
        return JsonResponse({'status': 'success', 'unread_count': 0, 'total_count': 0})

    messages.success(request, "Arifa zote zimefutwa kikamilifu.")
    return redirect(request.META.get('HTTP_REFERER', 'analytics:dashboard'))


@login_required(login_url='/login/')
def my_fines_view(request):
    """
    Dedicated Faini na Adhabu Zangu Page for Member (/members/my-fines/).
    Ultra-professional disciplinary management desk:
    - Summary KPIs: Unpaid Fines (Red Alert), Paid Fines (Green), Discipline Rating.
    - Disciplinary History Table (Tabs: Unpaid vs Paid History).
    - Direct 'Lipa / Ripoti Malipo ya Faini' Modal with M-Pesa, Tigo Pesa, Airtel Money, Bank, Cash.
    - Automatic alert dispatch to Treasurer, Secretary, and Chairperson.
    """
    user = request.user
    member = get_user_member_profile(user)

    if request.method == 'POST':
        action = request.POST.get('action')
        if action in ['pay_fine', 'report_fine']:
            fine_id = request.POST.get('fine_id')
            payment_method = request.POST.get('payment_method', PaymentMethod.MPESA)
            reference_code = request.POST.get('reference_code', '').strip()
            fine = get_object_or_404(FinePenalty, id=fine_id, member=member)
            fine.is_paid = True
            fine.payment_date = date.today()
            fine.payment_method = payment_method
            fine.reference_code = reference_code
            fine.save()

            notify_member(
                member,
                title="✅ Malipo ya Faini Yamethibitishwa",
                message=f"Malipo ya faini yako ya TZS {fine.amount:,.0f} ({fine.get_category_display()}) kupitia {payment_method} yamerekodiwa kikamilifu.",
                notification_type=SystemNotification.NotificationType.SUCCESS,
                icon="fa-receipt",
                link="/members/my-fines/"
            )
            notify_role(
                Member.Role.TREASURER,
                title="🪙 Malipo Mapya ya Faini",
                message=f"Mwanachama {member.full_name} amelipa faini ya TZS {fine.amount:,.0f} ({fine.get_category_display()}) kupitia {payment_method} (Kumb: {reference_code or 'Taslimu'}).",
                notification_type=SystemNotification.NotificationType.SUCCESS,
                icon="fa-receipt",
                link="/savings/treasury/"
            )
            notify_role(
                Member.Role.SECRETARY,
                title="📋 Malipo ya Faini",
                message=f"Mwanachama {member.full_name} amelipa faini ya TZS {fine.amount:,.0f} ({fine.get_category_display()}) kupitia {payment_method} (Kumb: {reference_code or 'Taslimu'}).",
                notification_type=SystemNotification.NotificationType.INFO,
                icon="fa-receipt",
                link="/loans/secretary/"
            )
            notify_role(
                Member.Role.CHAIRPERSON,
                title="📋 Malipo ya Faini",
                message=f"Mwanachama {member.full_name} amelipa faini ya TZS {fine.amount:,.0f} ({fine.get_category_display()}) kupitia {payment_method} (Kumb: {reference_code or 'Taslimu'}).",
                notification_type=SystemNotification.NotificationType.INFO,
                icon="fa-receipt",
                link="/loans/secretary/"
            )
            messages.success(request, f"Hongera! Malipo ya faini ya TZS {fine.amount:,.0f} ({fine.get_category_display()}) yamerekodiwa kwa mafanikio!")
            return redirect('members:my_fines')

    fines_qs = FinePenalty.objects.filter(member=member).order_by('-fine_date', '-created_at')
    unpaid_fines = fines_qs.filter(is_paid=False)
    paid_fines = fines_qs.filter(is_paid=True)

    total_unpaid_amount = unpaid_fines.aggregate(t=Sum('amount'))['t'] or Decimal('0.00')
    total_paid_amount = paid_fines.aggregate(t=Sum('amount'))['t'] or Decimal('0.00')
    total_fines_count = fines_qs.count()
    unpaid_count = unpaid_fines.count()

    # Discipline rating logic
    if unpaid_count == 0 and total_fines_count == 0:
        discipline_status = "Nidhamu Safi Kabisa"
        discipline_badge = "success"
        discipline_percent = 100
    elif unpaid_count == 0:
        discipline_status = "Nidhamu Nzuri (Hakuna Deni)"
        discipline_badge = "info"
        discipline_percent = 90
    elif unpaid_count == 1:
        discipline_status = "Inahitaji Marekebisho"
        discipline_badge = "warning"
        discipline_percent = 65
    else:
        discipline_status = "Hatari ya Kinidhamu"
        discipline_badge = "danger"
        discipline_percent = 35

    context = {
        'member': member,
        'fines_list': fines_qs,
        'unpaid_fines': unpaid_fines,
        'paid_fines': paid_fines,
        'total_unpaid_amount': total_unpaid_amount,
        'total_paid_amount': total_paid_amount,
        'total_fines_count': total_fines_count,
        'unpaid_count': unpaid_count,
        'discipline_status': discipline_status,
        'discipline_badge': discipline_badge,
        'discipline_percent': discipline_percent,
        'payment_methods': PaymentMethod.choices,
        'active_tab': 'my_fines',
    }
    return render(request, 'members/my_fines.html', context)



