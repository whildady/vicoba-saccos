from .services import sync_user_notifications, get_user_member_profile


def notifications_processor(request):
    """
    Universal Context Processor for KobaFlow:
    Makes notifications and user-specific system color palette available across ALL templates
    (including dashboard, loans, treasury, settings, system_admin, and Django admin).
    Guarantees strict per-user color isolation.
    """
    if not request.user.is_authenticated:
        return {
            'notifications': [],
            'unread_notifications_count': 0,
            'system_palette': {
                'primary': '#38bdf8',
                'secondary': '#6366f1',
                'name': 'cyber_cyan',
            }
        }

    try:
        notifications, unread_count = sync_user_notifications(request.user)
    except Exception:
        notifications = []
        unread_count = 0

    member = get_user_member_profile(request.user)
    primary = member.custom_primary_color if member and member.custom_primary_color else '#38bdf8'
    secondary = member.custom_secondary_color if member and member.custom_secondary_color else '#6366f1'
    palette_name = member.custom_palette_name if member and member.custom_palette_name else 'cyber_cyan'

    my_unpaid_fines_count = 0
    if member:
        try:
            from apps.savings.models import FinePenalty
            my_unpaid_fines_count = FinePenalty.objects.filter(member=member, is_paid=False).count()
        except Exception:
            my_unpaid_fines_count = 0

    return {
        'notifications': notifications,
        'unread_notifications_count': unread_count,
        'my_unpaid_fines_count': my_unpaid_fines_count,
        'system_palette': {
            'primary': primary,
            'secondary': secondary,
            'name': palette_name,
        }
    }
