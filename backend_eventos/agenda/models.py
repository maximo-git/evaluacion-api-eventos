from django.conf import settings
from django.db import models

class Categoria(models.Model):
    nombre = models.CharField(max_length=100)
    class Meta:
        ordering = ['nombre']
    def __str__(self): return self.nombre

class Etiqueta(models.Model):
    nombre = models.CharField(max_length=50)
    class Meta:
        ordering = ['nombre']
    def __str__(self): return self.nombre

class Evento(models.Model):
    titulo = models.CharField(max_length=200)
    descripcion = models.TextField()
    lugar = models.CharField(max_length=150)
    categoria = models.ForeignKey(Categoria, null=True, blank=True, on_delete=models.PROTECT, related_name='eventos')
    organizador = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='eventos')
    etiquetas = models.ManyToManyField(Etiqueta, through='EventoEtiqueta', related_name='eventos')
    class Meta:
        ordering = ['titulo']

class EventoEtiqueta(models.Model):
    evento = models.ForeignKey(Evento, on_delete=models.CASCADE)
    etiqueta = models.ForeignKey(Etiqueta, on_delete=models.PROTECT)
    posicion = models.PositiveIntegerField(default=0)
    class Meta:
        ordering = ['posicion']
        constraints = [models.UniqueConstraint(fields=['evento','etiqueta'], name='evento_etiqueta_unica')]
