from django.contrib import admin
from django.urls import path
from agenda.views import *
urlpatterns = [
    path('admin/', admin.site.urls),
    path('api/v1/auth/register/', RegisterView.as_view()),
    path('api/v1/auth/token/', LoginView.as_view()),
    path('api/v1/auth/token/refresh/', RefreshView.as_view()),
    path('api/v1/auth/profile/', ProfileView.as_view()),
    path('api/v1/categorias/', CategoriaListCreateView.as_view()),
    path('api/v1/categorias/<int:pk>/', CategoriaDetailView.as_view()),
    path('api/v1/etiquetas/', EtiquetaListCreateView.as_view()),
    path('api/v1/eventos/', EventoListCreateView.as_view()),
    path('api/v1/eventos/<int:pk>/', EventoDetailView.as_view()),
]
