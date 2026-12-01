from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static
from django.views.generic.base import RedirectView
from apps.members import views as member_views
from apps.savings import views as savings_views
from apps.loans import views as loans_views
from apps.analytics import views as analytics_views

urlpatterns = [
    path('favicon.ico', RedirectView.as_view(url='/static/img/favicon.ico', permanent=True)),
    path('admin/', admin.site.urls),
    path('', include('apps.analytics.urls')),
    path('members/', include('apps.members.urls')),
    path('savings/', include('apps.savings.urls')),
    path('loans/', include('apps.loans.urls')),
    
    # Direct Top-Level Navigation URLs (Updated)
    path('global-search/', analytics_views.global_search_view, name='global_search'),
    path('support/', analytics_views.support_view, name='support'),
    path('analytics/support/', analytics_views.support_view, name='analytics_support_alias'),
    path('login/', member_views.login_view, name='login'),
    path('register/', member_views.register_view, name='register'),
    path('logout/', member_views.logout_view, name='logout'),
    
    # Modern Authentication Endpoints
    path('auth/send-otp/', member_views.send_otp_view, name='send_otp'),
    path('auth/verify-otp/', member_views.verify_otp_view, name='verify_otp'),
    path('auth/verify/', member_views.verify_otp_page_view, name='verify_otp_page'),
    path('auth/google/login/', member_views.google_login_view, name='google_login'),
    path('auth/google/callback/', member_views.google_callback_view, name='google_callback'),
    path('auth/google/complete-profile/', member_views.google_complete_profile_view, name='google_complete_profile'),
    path('auth/google/one-tap/', member_views.google_one_tap_view, name='google_one_tap'),
    path('auth/google/set-password/', member_views.google_set_password_view, name='google_set_password'),
    
    path('my-account/', member_views.member_portal_view, name='my_account'),
    path('settings/', member_views.settings_view, name='settings'),
    path('settings/purge-account/', member_views.purge_my_account_view, name='purge_my_account'),
    path('settings/admin-purge-member/', member_views.admin_purge_member_view, name='admin_purge_member'),
    path('notifications/mark-all-read/', member_views.mark_all_notifications_read_view, name='mark_all_notifications_read'),
    path('notifications/clear-all/', member_views.clear_all_notifications_view, name='clear_all_notifications'),
    path('notifications/read/<int:notif_id>/', member_views.mark_notification_read_view, name='mark_notification_read'),
    path('notifications/delete/<int:notif_id>/', member_views.delete_single_notification_view, name='delete_single_notification'),
    path('treasury/', savings_views.treasury_portal_view, name='treasury'),
    path('secretary/', loans_views.secretary_portal_view, name='secretary'),
]

if settings.DEBUG:
    urlpatterns += static(settings.STATIC_URL, document_root=settings.STATICFILES_DIRS[0])
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)

# Customize Django Admin Header and Title
admin.site.site_header = "KobaFlow | VICOBA & SACCOS System"
admin.site.site_title = "KobaFlow Portal"
admin.site.index_title = "Utawala na Uendeshaji (Administration)"
