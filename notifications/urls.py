from django.urls import path
from .views import NotificationListView, NotificationDetailView, notifications_page

urlpatterns = [
    path('notifications/', notifications_page, name='notifications'),
    path('api/notifications/', NotificationListView.as_view(), name='notification-list'),
    path('api/notifications/<int:pk>/', NotificationDetailView.as_view(), name='notification-detail'),
]