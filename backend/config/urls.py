"""
URL configuration for config project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/5.0/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""
from django.contrib import admin
from django.urls import include, path
from catalog.urls import direct_router as catalog_direct_router
from users.views import (
    ChangePasswordView,
    LoginView,
    LogoutView,
    MerchantPasswordRecoveryConfirmView,
    MerchantPasswordRecoveryRequestView,
    RefreshView,
    SuperAdminAdministrativeResetConfirmView,
    SuperAdminAdministrativeResetRequestView,
    SuperAdminCreateMerchantView,
    SuperAdminResetMerchantPasswordView,
    SuperAdminUpdateMerchantView,
    SuperAdminLoginView,
    SuperAdminSelfRecoveryConfirmView,
    SuperAdminSelfRecoveryRequestView,
)
from customers.views import CustomerOrderCancellationView

urlpatterns = [
    path('admin/', admin.site.urls),
    path('api/v1/auth/login/', LoginView.as_view(), name='auth-login'),
    path('api/v1/auth/super-admin/login/', SuperAdminLoginView.as_view(), name='auth-super-admin-login'),
    path('api/v1/super-admin/merchants/', SuperAdminCreateMerchantView.as_view(), name='super-admin-merchant-create'),
    path('api/v1/super-admin/merchants/<int:pk>/', SuperAdminUpdateMerchantView.as_view(), name='super-admin-merchant-update'),
    path('api/v1/super-admin/merchants/<int:pk>/reset-password/', SuperAdminResetMerchantPasswordView.as_view(), name='super-admin-merchant-reset-password'),
    path('api/v1/auth/super-admin/recovery/', SuperAdminSelfRecoveryRequestView.as_view(), name='auth-super-admin-recovery-request'),
    path('api/v1/auth/super-admin/recovery/confirm/', SuperAdminSelfRecoveryConfirmView.as_view(), name='auth-super-admin-recovery-confirm'),
    path('api/v1/auth/super-admin/password-reset-requests/', SuperAdminAdministrativeResetRequestView.as_view(), name='auth-super-admin-reset-request'),
    path('api/v1/auth/super-admin/password-reset-requests/confirm/', SuperAdminAdministrativeResetConfirmView.as_view(), name='auth-super-admin-reset-confirm'),
    path('api/v1/auth/change-password/', ChangePasswordView.as_view(), name='auth-change-password'),
    path('api/v1/auth/merchant-password-recovery/', MerchantPasswordRecoveryRequestView.as_view(), name='auth-merchant-password-recovery-request'),
    path('api/v1/auth/merchant-password-recovery/confirm/', MerchantPasswordRecoveryConfirmView.as_view(), name='auth-merchant-password-recovery-confirm'),
    path('api/v1/auth/logout/', LogoutView.as_view(), name='auth-logout'),
    path('api/v1/auth/refresh/', RefreshView.as_view(), name='auth-refresh'),
    path('api/v1/shops/', include('shops.urls')),
    path('api/v1/', include('campaigns.urls')),
    path('api/v1/catalog/', include('catalog.urls')),
    path('api/v1/inventory/', include('inventory.urls')),
    path('api/v1/customers/', include('customers.urls')),
    path('api/v1/customer/orders/<int:order_id>/cancellation/', CustomerOrderCancellationView.as_view(), name='customer-order-cancellation'),
    # Item/validate/customer routes only; each one requires the cart's secret X-Cart-Token.
    path('api/v1/cart/', include('cart.urls')),
    path('api/v1/', include('orders.urls')),
    path('api/v1/analytics/', include('analytics.urls')),
    path('api/v1/master-products/', include((catalog_direct_router.urls, 'master-products-direct'))),
]

import os

from django.conf import settings
from django.urls import re_path

from config.media import serve_media

# Uploaded images are served by Django only in debug or when SERVE_MEDIA=True (otherwise they
# belong on object storage / a separate domain). Always through serve_media: images only, with
# nosniff and a sandboxing Content-Security-Policy.
if not settings.AWS_STORAGE_BUCKET_NAME and (
    settings.DEBUG or os.environ.get('SERVE_MEDIA', '').lower() in {'true', '1', 'yes'}
):
    urlpatterns += [
        re_path(
            r'^%s(?P<path>.*)$' % settings.MEDIA_URL.lstrip('/'),
            serve_media,
            {'document_root': settings.MEDIA_ROOT},
        )
    ]
