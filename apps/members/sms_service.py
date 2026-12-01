"""
KobaFlow SMS & Phone Verification Service.
Supports live SMS delivery via Beem Africa, NextSMS, Twilio, or local Simulation / Test Mode.
Specially designed for Tanzania telecom networks: Vodacom (M-Pesa), Airtel, Tigo, Halotel.
"""

import json
import logging
import urllib.request
import urllib.parse
from decouple import config

logger = logging.getLogger(__name__)

def format_tanzania_phone(phone_raw):
    """
    Standardizes Tanzania phone numbers to international format: e.g. 2557XXXXXXXX or +2557XXXXXXXX.
    Accepts: 07XXXXXXXX, 06XXXXXXXX, +2557XXXXXXXX, 2557XXXXXXXX.
    """
    if not phone_raw:
        return ""
    clean = "".join([c for c in str(phone_raw) if c.isdigit()])
    if clean.startswith("0") and len(clean) == 10:
        return f"255{clean[1:]}"
    elif clean.startswith("255") and len(clean) == 12:
        return clean
    elif len(clean) == 9:
        return f"255{clean}"
    return clean

def mask_phone_number(phone_raw):
    """
    Masks a phone number for privacy display:
    e.g. +255 711 223 344 -> +255 711 *** *44 or 0711 *** *44.
    """
    if not phone_raw:
        return ""
    phone_str = str(phone_raw).strip()
    digits = [c for c in phone_str if c.isdigit()]
    if len(digits) >= 9:
        prefix = "".join(digits[:5])
        suffix = "".join(digits[-2:])
        if phone_str.startswith("+"):
            return f"+{prefix[:3]} {prefix[3:]} *** *{suffix}"
        elif phone_str.startswith("0"):
            return f"{prefix[:4]} *** *{suffix}"
        return f"{prefix} *** *{suffix}"
    return phone_str

def send_otp_sms(phone_number, otp_code, user_name=None):
    """
    Dispatches a 6-digit OTP verification code via SMS to the member's mobile phone.
    Returns: dict with 'success': bool, 'mode': 'live' | 'simulation', 'message': str
    """
    formatted_phone = format_tanzania_phone(phone_number)
    display_name = user_name or "Mwanachama"
    sms_text = f"KobaFlow: Habari {display_name}, kodi yako ya uthibitisho ni {otp_code}. Inamalizika baada ya dakika 10. Usishiriki na mtu yeyote."

    # 1. Check for KilaKona SMS Gateway (Tanzania - messaging.kilakona.co.tz)
    kilakona_api_key = config('KILAKONA_API_KEY', default='').strip()
    kilakona_api_secret = config('KILAKONA_API_SECRET', default='').strip()
    kilakona_sender_id = config('KILAKONA_SENDER_ID', default='').strip()

    if kilakona_api_key and kilakona_api_secret and formatted_phone:
        try:
            contact_number = formatted_phone.replace('+', '').strip()
            payload_data = {
                "senderId": kilakona_sender_id,
                "messageType": "text",
                "message": sms_text,
                "contacts": contact_number
            }
            payload = json.dumps(payload_data).encode('utf-8')

            req = urllib.request.Request(
                "https://messaging.kilakona.co.tz/api/v1/vendor/message/send",
                data=payload,
                headers={
                    "Content-Type": "application/json",
                    "api_key": kilakona_api_key,
                    "api_secret": kilakona_api_secret
                },
                method='POST'
            )
            with urllib.request.urlopen(req, timeout=10) as response:
                result = json.loads(response.read().decode('utf-8'))
                shoot_id = result.get('data', {}).get('shootId', 'N/A')
                print(f"\n📱 [KILAKONA SMS DISPATCH] -> To: {contact_number} | OTP Code: {otp_code} | shootId: {shoot_id} | Response: {result}\n")
                logger.info(f"KilaKona SMS dispatched to {contact_number}: {result}")
                if result.get('success') or result.get('code') in [200, 201]:
                    return {'success': True, 'mode': 'live', 'provider': 'KilaKona', 'message': 'SMS ya uthibitisho imetumwa kwenye simu yako.'}
                else:
                    err_msg = result.get('message', 'Hitilafu ya utumaji SMS kupitia KilaKona')
                    logger.warning(f"KilaKona SMS responded with error: {result}")
                    return {'success': False, 'mode': 'live', 'provider': 'KilaKona', 'message': err_msg}
        except urllib.error.HTTPError as he:
            err_body = he.read().decode('utf-8', errors='ignore')
            logger.error(f"KilaKona SMS HTTPError {he.code}: {err_body}")
            return {'success': False, 'mode': 'live', 'provider': 'KilaKona', 'message': f"KilaKona API Error ({he.code}): {err_body}"}
        except Exception as e:
            logger.error(f"KilaKona SMS delivery failed: {e}")
            return {'success': False, 'mode': 'live', 'provider': 'KilaKona', 'message': str(e)}

    # 2. Check for Beem Africa (Tanzania SMS Gateway)
    beem_api_key = config('BEEM_API_KEY', default='').strip()
    beem_secret_key = config('BEEM_SECRET_KEY', default='').strip()
    beem_sender = config('BEEM_SENDER_NAME', default='INFO').strip()

    if beem_api_key and beem_secret_key and formatted_phone:
        try:
            import base64
            auth_header = base64.b64encode(f"{beem_api_key}:{beem_secret_key}".encode('utf-8')).decode('utf-8')
            payload = json.dumps({
                "source_addr": beem_sender,
                "schedule_time": "",
                "encoding": 0,
                "message": sms_text,
                "recipients": [{"recipient_id": 1, "dest_addr": formatted_phone}]
            }).encode('utf-8')

            req = urllib.request.Request(
                "https://api.beem.africa/v1/send",
                data=payload,
                headers={
                    "Content-Type": "application/json",
                    "Authorization": f"Basic {auth_header}"
                },
                method='POST'
            )
            with urllib.request.urlopen(req, timeout=8) as response:
                result = json.loads(response.read().decode('utf-8'))
                logger.info(f"Beem SMS dispatched to {formatted_phone}: {result}")
                return {'success': True, 'mode': 'live', 'provider': 'Beem Africa', 'message': 'SMS imetumwa kwenye simu yako.'}
        except Exception as e:
            logger.error(f"Beem SMS delivery failed: {e}")

    # 2. Check for NextSMS (Tanzania SMS Gateway)
    nextsms_user = config('NEXTSMS_USERNAME', default='').strip()
    nextsms_pass = config('NEXTSMS_PASSWORD', default='').strip()
    nextsms_sender = config('NEXTSMS_SENDER', default='NEXTSMS').strip()

    if nextsms_user and nextsms_pass and formatted_phone:
        try:
            import base64
            auth_header = base64.b64encode(f"{nextsms_user}:{nextsms_pass}".encode('utf-8')).decode('utf-8')
            payload = json.dumps({
                "from": nextsms_sender,
                "to": formatted_phone,
                "text": sms_text
            }).encode('utf-8')

            req = urllib.request.Request(
                "https://messaging-service.co.tz/api/sms/v1/text/single",
                data=payload,
                headers={
                    "Content-Type": "application/json",
                    "Authorization": f"Basic {auth_header}"
                },
                method='POST'
            )
            with urllib.request.urlopen(req, timeout=8) as response:
                result = json.loads(response.read().decode('utf-8'))
                logger.info(f"NextSMS dispatched to {formatted_phone}: {result}")
                return {'success': True, 'mode': 'live', 'provider': 'NextSMS', 'message': 'SMS imetumwa kwenye simu yako.'}
        except Exception as e:
            logger.error(f"NextSMS delivery failed: {e}")

    # 3. Check for Twilio SMS Gateway (Global)
    twilio_sid = config('TWILIO_ACCOUNT_SID', default='').strip()
    twilio_token = config('TWILIO_AUTH_TOKEN', default='').strip()
    twilio_from = config('TWILIO_PHONE_NUMBER', default='').strip()

    if twilio_sid and twilio_token and twilio_from and formatted_phone:
        try:
            import base64
            auth_header = base64.b64encode(f"{twilio_sid}:{twilio_token}".encode('utf-8')).decode('utf-8')
            target_phone = f"+{formatted_phone}" if not formatted_phone.startswith("+") else formatted_phone
            data = urllib.parse.urlencode({
                'From': twilio_from,
                'To': target_phone,
                'Body': sms_text
            }).encode('utf-8')

            req = urllib.request.Request(
                f"https://api.twilio.com/2010-04-01/Accounts/{twilio_sid}/Messages.json",
                data=data,
                headers={
                    "Authorization": f"Basic {auth_header}",
                    "Content-Type": "application/x-www-form-urlencoded"
                },
                method='POST'
            )
            with urllib.request.urlopen(req, timeout=10) as response:
                result = json.loads(response.read().decode('utf-8'))
                logger.info(f"Twilio SMS dispatched to {target_phone}: {result.get('sid')}")
                return {'success': True, 'mode': 'live', 'provider': 'Twilio', 'message': 'SMS imetumwa kupitia Twilio.'}
        except Exception as e:
            logger.error(f"Twilio SMS delivery failed: {e}")

    # 4. Check for Africa's Talking (Pan-African SMS Gateway)
    at_username = config('AFRICASTALKING_USERNAME', default='').strip()
    at_api_key = config('AFRICASTALKING_API_KEY', default='').strip()
    at_sender = config('AFRICASTALKING_SENDER_ID', default='').strip()

    if at_username and at_api_key and formatted_phone:
        try:
            target_phone = f"+{formatted_phone}" if not formatted_phone.startswith("+") else formatted_phone
            post_data = {
                'username': at_username,
                'to': target_phone,
                'message': sms_text,
            }
            if at_sender:
                post_data['from'] = at_sender

            data = urllib.parse.urlencode(post_data).encode('utf-8')
            endpoint = "https://api.sandbox.africastalking.com/version1/messaging" if at_username == "sandbox" else "https://api.africastalking.com/version1/messaging"

            req = urllib.request.Request(
                endpoint,
                data=data,
                headers={
                    "apiKey": at_api_key,
                    "Accept": "application/json",
                    "Content-Type": "application/x-www-form-urlencoded"
                },
                method='POST'
            )
            with urllib.request.urlopen(req, timeout=10) as response:
                result = json.loads(response.read().decode('utf-8'))
                logger.info(f"Africa's Talking SMS dispatched to {target_phone}: {result}")
                return {'success': True, 'mode': 'live', 'provider': "Africa's Talking", 'message': "SMS imetumwa kupitia Africa's Talking."}
        except Exception as e:
            logger.error(f"Africa's Talking SMS delivery failed: {e}")

    # 5. Default Simulation / Trial Mode (When No Telecom Gateway Keys are Configured)
    # Logs message to console and server logs.
    logger.info(f"[SMS SIMULATOR / NO GATEWAY KEY] --> Sent to {phone_number} ({formatted_phone}): {sms_text}")
    print(f"\n📱 ==================== KOBAFLOW SMS SIMULATOR ====================")
    print(f"TO: {phone_number} ({formatted_phone})")
    print(f"CODE: {otp_code}")
    print(f"MESSAGE: {sms_text}")
    print(f"NOTICE: Hakuna funguo za SMS Gateway zilizowekwa kwenye .env (Beem, NextSMS, Twilio, au Africa's Talking).")
    print(f"===================================================================\n")

    return {
        'success': True,
        'mode': 'simulation',
        'provider': 'Simulator (No Gateway Key Configured)',
        'phone': phone_number,
        'code': otp_code,
        'message': f"Kodi ya uthibitisho imetolewa kwa {mask_phone_number(phone_number)}."
    }
