import json
import logging
import os
from urllib.request import Request, urlopen
from urllib.error import URLError
from uuid import uuid5, NAMESPACE_URL
from django.contrib.auth import get_user_model
from django.contrib.auth.password_validation import validate_password
from django.core.exceptions import ValidationError as DjangoValidationError
from django.db import transaction, IntegrityError
from rest_framework import serializers
from rest_framework.exceptions import ValidationError, NotFound, APIException
from rest_framework.response import Response
from rest_framework_simplejwt.token_blacklist.models import OutstandingToken, BlacklistedToken
from .models import Perfil

User = get_user_model()
log = logging.getLogger(__name__)
EDIFICIOS = [uuid5(NAMESPACE_URL, 'edificare-fabre:'+k) for k in ('brindizi','wabi-sabi')]

def es_general(user):
    return bool(user.is_authenticated and user.is_active and getattr(getattr(user,'perfil',None),'rol',None)=='ADMIN_GENERAL')

def catalogo():
    token = os.getenv('FINANCE_INTERNAL_TOKEN','')
    if not token:
        raise APIException('Servicio financiero no configurado.')
    base = os.getenv('FINANCE_INTERNAL_URL','http://127.0.0.1:18002').rstrip('/')
    try:
        with urlopen(Request(base+'/api/interno/fabre/consolidado/', headers={'X-Internal-Token':token}), timeout=8) as r:
            return json.load(r)
    except (URLError, OSError, ValueError):
        raise APIException('No se pudo consultar Finance.')

class Alta(serializers.Serializer):
    correo=serializers.EmailField(max_length=150)
    nombres=serializers.CharField(max_length=150)
    apellidos=serializers.CharField(max_length=150)
    password=serializers.CharField(write_only=True, trim_whitespace=False, min_length=12, max_length=128)
    rol=serializers.ChoiceField(choices=['ADMIN_EDIFICIO','RESIDENTE'])
    edificio_id=serializers.UUIDField()
    departamento_id=serializers.UUIDField(required=False, allow_null=True)

class Edicion(serializers.Serializer):
    correo=serializers.EmailField(max_length=150,required=False)
    nombres=serializers.CharField(max_length=150,required=False)
    apellidos=serializers.CharField(max_length=150,required=False)
    password=serializers.CharField(write_only=True,trim_whitespace=False,min_length=12,max_length=128,required=False)
    activo=serializers.BooleanField(required=False)

def clave_valida(clave,user):
    try: validate_password(clave,user=user)
    except DjangoValidationError as e: raise ValidationError({'password':e.messages})

def usuarios_general(request):
    from .views import datos_usuario
    qs=User.objects.filter(perfil__edificio_id__in=EDIFICIOS,perfil__rol__in=['ADMIN_EDIFICIO','RESIDENTE']).select_related('perfil')
    if request.method=='GET':
        if request.query_params.get('vista')=='consolidado':
            return Response(catalogo())
        return Response([datos_usuario(u) for u in qs.order_by('id')])
    s=Alta(data=request.data)
    if set(request.data)-set(s.fields): raise ValidationError('Campos no permitidos.')
    s.is_valid(raise_exception=True)
    d=s.validated_data
    ed=d['edificio_id']; dep=d.get('departamento_id'); rol=d['rol']
    if ed not in EDIFICIOS: raise ValidationError('Edificio no autorizado.')
    edificio=next((e for e in catalogo() if e['id']==str(ed)),None)
    if not edificio or not edificio['activo']: raise ValidationError('Edificio no operativo.')
    if rol=='RESIDENTE' and (not dep or str(dep) not in {x['id'] for x in edificio['departamentos'] if x['activo']}):
        raise ValidationError('Departamento no disponible en ese edificio.')
    if rol=='ADMIN_EDIFICIO' and dep: raise ValidationError('Un administrador no requiere departamento.')
    correo=d['correo'].lower()
    if User.objects.filter(email__iexact=correo).exists(): raise ValidationError('Correo ya registrado.')
    u=User(username=correo,email=correo,first_name=d['nombres'],last_name=d['apellidos'])
    clave_valida(d['password'],u)
    try:
        with transaction.atomic():
            u.set_password(d['password']); u.save()
            Perfil.objects.create(usuario=u,rol=rol,edificio_id=ed,departamento_id=dep)
    except IntegrityError: raise ValidationError('No se pudo crear la cuenta.')
    log.info('Alta general actor=%s usuario=%s',request.user.pk,u.pk)
    return Response(datos_usuario(u),status=201)

@transaction.atomic
def editar_general(request,pk):
    from .views import datos_usuario
    u=User.objects.select_for_update().filter(pk=pk,perfil__edificio_id__in=EDIFICIOS,perfil__rol__in=['ADMIN_EDIFICIO','RESIDENTE'],is_superuser=False,is_staff=False).first()
    if not u: raise NotFound('Cuenta no encontrada.')
    s=Edicion(data=request.data)
    if set(request.data)-set(s.fields): raise ValidationError('Campos no permitidos.')
    s.is_valid(raise_exception=True); d=s.validated_data
    for k,f in [('nombres','first_name'),('apellidos','last_name')]:
        if k in d: setattr(u,f,d[k])
    if 'correo' in d:
        correo=d['correo'].lower()
        if User.objects.exclude(pk=u.pk).filter(email__iexact=correo).exists(): raise ValidationError('Correo ya registrado.')
        u.email=correo; u.username=correo
    if 'activo' in d: u.is_active=d['activo']
    if 'password' in d:
        clave_valida(d['password'],u); u.set_password(d['password'])
    try:
        with transaction.atomic(): u.save()
    except IntegrityError: raise ValidationError('Correo no disponible.')
    if 'password' in d or not u.is_active:
        for token in OutstandingToken.objects.filter(user=u):
            BlacklistedToken.objects.get_or_create(token=token)
    log.info('Edicion general actor=%s usuario=%s campos=%s',request.user.pk,u.pk,','.join(sorted(d)))
    return Response(datos_usuario(u))
