from django.urls import path
from . import views

urlpatterns = [
    path('', views.index, name='index'),
    path('api/tasks/', views.create_task, name='create_task'),
    path('api/tasks/<int:pk>/', views.update_task, name='update_task'),
    path('api/tasks/<int:pk>/delete/', views.delete_task, name='delete_task'),
    path('health/', views.health, name='health'),
]
