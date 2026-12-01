from django.urls import path
from . import views

app_name = 'members'

urlpatterns = [
    path('login/', views.login_view, name='login'),
    path('register/', views.register_view, name='register'),
    path('logout/', views.logout_view, name='logout'),
    
    # Modern Authentication Endpoints (Email/Phone OTP & Google OAuth)
    path('auth/send-otp/', views.send_otp_view, name='send_otp'),
    path('auth/verify-otp/', views.verify_otp_view, name='verify_otp'),
    path('auth/verify/', views.verify_otp_page_view, name='verify_otp_page'),
    path('auth/google/login/', views.google_login_view, name='google_login'),
    path('auth/google/callback/', views.google_callback_view, name='google_callback'),
    path('auth/google/complete-profile/', views.google_complete_profile_view, name='google_complete_profile'),
    path('auth/google/one-tap/', views.google_one_tap_view, name='google_one_tap'),
    path('auth/google/set-password/', views.google_set_password_view, name='google_set_password'),
    
    path('my-account/', views.member_portal_view, name='my_account'),
    path('settings/', views.settings_view, name='settings'),
    path('settings/purge-account/', views.purge_my_account_view, name='purge_my_account'),
    path('settings/admin-purge-member/', views.admin_purge_member_view, name='admin_purge_member'),
    path('my-shares/', views.my_shares_view, name='my_shares'),
    path('my-savings/', views.my_savings_view, name='my_savings'),
    path('my-loans/', views.my_loans_view, name='my_loans'),
    path('my-guarantees/', views.my_guarantees_view, name='my_guarantees'),
    path('my-fines/', views.my_fines_view, name='my_fines'),
    path('notifications/read/<int:notif_id>/', views.mark_notification_read_view, name='mark_notification_read'),
    path('notifications/mark-all-read/', views.mark_all_notifications_read_view, name='mark_all_notifications_read'),
    path('notifications/clear-all/', views.clear_all_notifications_view, name='clear_all_notifications'),
    path('notifications/delete/<int:notif_id>/', views.delete_single_notification_view, name='delete_single_notification'),
]
