from django.contrib.auth import authenticate, get_user_model
from django.db.models import Q
from django.http import Http404
from rest_framework import status
from rest_framework.exceptions import NotFound, ValidationError, PermissionDenied, NotAuthenticated
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework_simplejwt.serializers import TokenObtainPairSerializer, TokenRefreshSerializer
from rest_framework_simplejwt.exceptions import InvalidToken
from .models import Categoria, Etiqueta, Evento
from .serializers import UserSerializer, RegisterSerializer, CategoriaSerializer, EtiquetaSerializer, EventoSerializer

User = get_user_model()

def require_token(view):
    view.permission_classes = [IsAuthenticated]
    view.check_permissions(view.request)

def get_or_404(model, pk):
    try: return model.objects.get(pk=pk)
    except model.DoesNotExist: raise NotFound('El recurso solicitado no existe.')

class RegisterView(APIView):
    permission_classes = [AllowAny]
    def post(self, request):
        serializer = RegisterSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        return Response(UserSerializer(serializer.save()).data, status=201)

class LoginView(APIView):
    permission_classes = [AllowAny]
    def post(self, request):
        serializer = TokenObtainPairSerializer(data=request.data)
        try: serializer.is_valid(raise_exception=True)
        except Exception: return Response({'detail':'Las credenciales no son válidas.'}, status=401)
        return Response({'access': serializer.validated_data['access'], 'refresh': serializer.validated_data['refresh']})

class RefreshView(APIView):
    permission_classes = [AllowAny]
    def post(self, request):
        serializer = TokenRefreshSerializer(data=request.data)
        try: serializer.is_valid(raise_exception=True)
        except Exception: return Response({'detail':'El refresh no es válido o ha vencido.'}, status=401)
        return Response({'access': serializer.validated_data['access']})

class ProfileView(APIView):
    permission_classes = [IsAuthenticated]
    def get(self, request): return Response(UserSerializer(request.user).data)

class CategoriaListCreateView(APIView):
    permission_classes = [AllowAny]
    def get(self, request): return Response(CategoriaSerializer(Categoria.objects.all().order_by('nombre'), many=True).data)
    def post(self, request):
        if not request.user.is_authenticated: raise NotAuthenticated('Se requiere un token de acceso.')
        serializer = CategoriaSerializer(data=request.data); serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response(CategoriaSerializer(serializer.instance).data, status=201)

class CategoriaDetailView(APIView):
    permission_classes = [AllowAny]
    def get(self, request, pk): return Response(CategoriaSerializer(get_or_404(Categoria, pk)).data)
    def _protected(self, request):
        if not request.user.is_authenticated: raise NotAuthenticated('Se requiere un token de acceso.')
    def put(self, request, pk):
        self._protected(request); obj = get_or_404(Categoria, pk)
        serializer = CategoriaSerializer(obj, data=request.data); serializer.is_valid(raise_exception=True); serializer.save()
        return Response(serializer.data)
    def patch(self, request, pk):
        self._protected(request); obj = get_or_404(Categoria, pk)
        serializer = CategoriaSerializer(obj, data=request.data, partial=True); serializer.is_valid(raise_exception=True); serializer.save()
        return Response(serializer.data)
    def delete(self, request, pk):
        self._protected(request); obj = get_or_404(Categoria, pk)
        if obj.eventos.exists(): return Response({'detail':'No se puede eliminar una categoría que tiene eventos asociados.'}, status=409)
        obj.delete(); return Response(status=204)

class EtiquetaListCreateView(APIView):
    permission_classes = [AllowAny]
    def get(self, request): return Response(EtiquetaSerializer(Etiqueta.objects.all().order_by('nombre'), many=True).data)
    def post(self, request):
        if not request.user.is_authenticated: raise NotAuthenticated('Se requiere un token de acceso.')
        serializer = EtiquetaSerializer(data=request.data); serializer.is_valid(raise_exception=True); serializer.save()
        return Response(serializer.data, status=201)

def optional_user(request):
    if request.auth is not None and request.user and request.user.is_authenticated: return request.user
    return None

class EventoListCreateView(APIView):
    permission_classes = [AllowAny]
    def get(self, request):
        qs = Evento.objects.select_related('categoria','organizador').prefetch_related('eventoetiqueta_set__etiqueta').all()
        search = request.query_params.get('search','')
        if search: qs = qs.filter(Q(titulo__icontains=search)|Q(descripcion__icontains=search)|Q(lugar__icontains=search))
        categoria = request.query_params.get('categoria')
        if categoria and categoria.isdigit(): qs = qs.filter(categoria_id=int(categoria))
        if request.query_params.get('mios') == '1' and optional_user(request): qs = qs.filter(organizador=optional_user(request))
        ordering = request.query_params.get('ordering','titulo')
        if ordering.lstrip('-') not in ('titulo','id'): ordering = 'titulo'
        qs = qs.order_by(ordering)
        try: page_num = int(request.query_params.get('page','1'))
        except ValueError: page_num = 1
        try: page_size = int(request.query_params.get('page_size','6'))
        except ValueError: page_size = 6
        page_size = max(1, min(page_size, 50))
        total = qs.count(); total_pages = max(1, (total + page_size - 1)//page_size)
        if page_num < 1 or page_num > total_pages: return Response({'detail':'La página solicitada no existe.'}, status=404)
        start = (page_num-1)*page_size; items = list(qs[start:start+page_size])
        def link(n):
            if n < 1 or n > total_pages: return None
            params = request.query_params.copy(); params['page'] = n
            return request.build_absolute_uri(request.path + '?' + params.urlencode())
        return Response({'count':total,'next':link(page_num+1),'previous':link(page_num-1),'results':EventoSerializer(items, many=True).data})
    def post(self, request):
        if not request.user.is_authenticated: raise NotAuthenticated('Se requiere un token de acceso.')
        data = request.data.copy(); data.pop('organizador', None)
        serializer = EventoSerializer(data=data); serializer.is_valid(raise_exception=True)
        serializer.save(organizador=request.user)
        return Response(EventoSerializer(serializer.instance).data, status=201)

class EventoDetailView(APIView):
    permission_classes = [AllowAny]
    def get(self, request, pk): return Response(EventoSerializer(get_or_404(Evento, pk)).data)
    def _protected(self, request, pk):
        if not request.user.is_authenticated: raise NotAuthenticated('Se requiere un token de acceso.')
        obj = get_or_404(Evento, pk)
        if obj.organizador_id != request.user.id: raise PermissionDenied('No tienes permiso para modificar este evento.')
        return obj
    def put(self, request, pk):
        obj = self._protected(request, pk); data = request.data.copy(); data.pop('organizador', None)
        serializer = EventoSerializer(obj, data=data); serializer.is_valid(raise_exception=True); serializer.save()
        return Response(EventoSerializer(serializer.instance).data)
    def patch(self, request, pk):
        obj = self._protected(request, pk); data = request.data.copy(); data.pop('organizador', None)
        serializer = EventoSerializer(obj, data=data, partial=True); serializer.is_valid(raise_exception=True); serializer.save()
        return Response(EventoSerializer(serializer.instance).data)
    def delete(self, request, pk):
        obj = self._protected(request, pk); obj.delete(); return Response(status=204)
