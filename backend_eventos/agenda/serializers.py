from django.contrib.auth import get_user_model
from django.contrib.auth.password_validation import validate_password
from rest_framework import serializers
from .models import Categoria, Etiqueta, Evento, EventoEtiqueta

User = get_user_model()

class UserSerializer(serializers.ModelSerializer):
    class Meta:
        model = User; fields = ['id','username','email']; read_only_fields = ['id']

class RegisterSerializer(serializers.Serializer):
    username = serializers.CharField(max_length=150)
    email = serializers.EmailField(required=False, allow_blank=True)
    password = serializers.CharField(write_only=True)
    password2 = serializers.CharField(write_only=True)
    def validate_username(self, value):
        if User.objects.filter(username=value).exists(): raise serializers.ValidationError('Este nombre de usuario ya está registrado.')
        return value
    def validate(self, data):
        if data.get('password') != data.get('password2'):
            raise serializers.ValidationError({'password2': ['Las contraseñas no coinciden.']})
        try: validate_password(data.get('password'), user=User(username=data.get('username')))
        except Exception as e: raise serializers.ValidationError({'password': [str(x) for x in e.messages]})
        return data
    def create(self, validated_data):
        validated_data.pop('password2')
        return User.objects.create_user(**validated_data)

class CategoriaSerializer(serializers.ModelSerializer):
    nombre = serializers.CharField(required=True, allow_blank=False, max_length=100, trim_whitespace=True)
    class Meta: model = Categoria; fields = ['id','nombre']; read_only_fields = ['id']
    def validate_nombre(self, value):
        if not value.strip(): raise serializers.ValidationError('Este campo no puede estar vacío.')
        return value.strip()

class EtiquetaSerializer(serializers.ModelSerializer):
    nombre = serializers.CharField(required=True, allow_blank=False, max_length=50, trim_whitespace=True)
    class Meta: model = Etiqueta; fields = ['id','nombre']; read_only_fields = ['id']
    def validate_nombre(self, value):
        if not value.strip(): raise serializers.ValidationError('Este campo no puede estar vacío.')
        return value.strip()

class EventoSerializer(serializers.ModelSerializer):
    categoria = serializers.PrimaryKeyRelatedField(queryset=Categoria.objects.all(), allow_null=True, required=False)
    etiquetas = serializers.PrimaryKeyRelatedField(queryset=Etiqueta.objects.all(), many=True, required=False)
    categoria_detalle = serializers.SerializerMethodField()
    etiquetas_detalle = serializers.SerializerMethodField()
    organizador = serializers.CharField(source='organizador.username', read_only=True)
    class Meta:
        model = Evento
        fields = ['id','titulo','descripcion','lugar','categoria','categoria_detalle','etiquetas','etiquetas_detalle','organizador']
        read_only_fields = ['id','categoria_detalle','etiquetas_detalle','organizador']
    def validate_titulo(self, value):
        value = value.strip()
        if len(value) < 3: raise serializers.ValidationError('Debe tener al menos 3 caracteres.')
        return value
    def validate_descripcion(self, value):
        value = value.strip()
        if len(value) < 10: raise serializers.ValidationError('Debe tener al menos 10 caracteres.')
        return value
    def validate_lugar(self, value):
        value = value.strip()
        if not value: raise serializers.ValidationError('Este campo no puede estar vacío.')
        return value
    def to_representation(self, instance):
        data = super().to_representation(instance)
        data['etiquetas'] = list(instance.eventoetiqueta_set.order_by('posicion').values_list('etiqueta_id', flat=True))
        data['etiquetas_detalle'] = [{'id': x.etiqueta_id, 'nombre': x.etiqueta.nombre} for x in instance.eventoetiqueta_set.select_related('etiqueta').order_by('posicion')]
        return data
    def get_categoria_detalle(self, obj):
        return {'id': obj.categoria.id, 'nombre': obj.categoria.nombre} if obj.categoria else None
    def get_etiquetas_detalle(self, obj):
        return [{'id': x.etiqueta.id, 'nombre': x.etiqueta.nombre} for x in obj.eventoetiqueta_set.select_related('etiqueta').order_by('posicion')]
    def create(self, validated_data):
        tags = validated_data.pop('etiquetas', [])
        event = Evento.objects.create(**validated_data)
        EventoEtiqueta.objects.bulk_create([EventoEtiqueta(evento=event, etiqueta=t, posicion=i) for i,t in enumerate(tags)])
        return event
    def update(self, instance, validated_data):
        tags = validated_data.pop('etiquetas', serializers.empty)
        for key, value in validated_data.items(): setattr(instance, key, value)
        instance.save()
        if tags is not serializers.empty:
            EventoEtiqueta.objects.filter(evento=instance).delete()
            EventoEtiqueta.objects.bulk_create([EventoEtiqueta(evento=instance, etiqueta=t, posicion=i) for i,t in enumerate(tags)])
        return instance
