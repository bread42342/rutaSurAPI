from django.db.models import ProtectedError
from django.http import Http404
from rest_framework import status
from rest_framework.response import Response
from rest_framework.views import APIView

from taller.models import Cliente, CategoriaServicio, Vehiculo, OrdenTrabajo
from taller.serializers import (
    ClienteSerializer,
    CategoriaServicioSerializer,
    VehiculoSerializer,
    OrdenTrabajoSerializer,
)


def obtener_objeto(modelo, pk):
    try:
        return modelo.objects.get(pk=pk)
    except modelo.DoesNotExist:
        raise Http404


def eliminar_objeto(objeto):
    try:
        objeto.delete()
    except ProtectedError:
        return Response(
            {'error': 'No se puede eliminar porque tiene órdenes de trabajo asociadas.'},
            status=status.HTTP_400_BAD_REQUEST,
        )
    return Response(status=status.HTTP_204_NO_CONTENT)


class ClienteList(APIView):
    def get(self, request):
        clientes = Cliente.objects.all().order_by('id')
        serializer = ClienteSerializer(clientes, many=True)
        return Response(serializer.data)

    def post(self, request):
        serializer = ClienteSerializer(data=request.data)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class ClienteDetail(APIView):
    def get(self, request, pk):
        cliente = obtener_objeto(Cliente, pk)
        serializer = ClienteSerializer(cliente)
        return Response(serializer.data)

    def put(self, request, pk):
        cliente = obtener_objeto(Cliente, pk)
        serializer = ClienteSerializer(cliente, data=request.data)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    def patch(self, request, pk):
        cliente = obtener_objeto(Cliente, pk)
        serializer = ClienteSerializer(cliente, data=request.data, partial=True)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    def delete(self, request, pk):
        cliente = obtener_objeto(Cliente, pk)
        return eliminar_objeto(cliente)


class CategoriaList(APIView):
    def get(self, request):
        categorias = CategoriaServicio.objects.all().order_by('id')

        activa = request.query_params.get('activa')
        if activa is not None:
            if activa.lower() in ('true', '1'):
                categorias = categorias.filter(activa=True)
            elif activa.lower() in ('false', '0'):
                categorias = categorias.filter(activa=False)
            else:
                return Response(
                    {'error': 'El filtro activa debe ser true o false.'},
                    status=status.HTTP_400_BAD_REQUEST,
                )

        serializer = CategoriaServicioSerializer(categorias, many=True)
        return Response(serializer.data)

    def post(self, request):
        serializer = CategoriaServicioSerializer(data=request.data)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class CategoriaDetail(APIView):
    def get(self, request, pk):
        categoria = obtener_objeto(CategoriaServicio, pk)
        serializer = CategoriaServicioSerializer(categoria)
        return Response(serializer.data)

    def put(self, request, pk):
        categoria = obtener_objeto(CategoriaServicio, pk)
        serializer = CategoriaServicioSerializer(categoria, data=request.data)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    def patch(self, request, pk):
        categoria = obtener_objeto(CategoriaServicio, pk)
        serializer = CategoriaServicioSerializer(categoria, data=request.data, partial=True)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    def delete(self, request, pk):
        categoria = obtener_objeto(CategoriaServicio, pk)
        return eliminar_objeto(categoria)


class VehiculoList(APIView):
    def get(self, request):
        vehiculos = Vehiculo.objects.select_related('propietario').order_by('id')
        serializer = VehiculoSerializer(vehiculos, many=True)
        return Response(serializer.data)

    def post(self, request):
        serializer = VehiculoSerializer(data=request.data)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class VehiculoDetail(APIView):
    def get(self, request, pk):
        vehiculo = obtener_objeto(Vehiculo, pk)
        serializer = VehiculoSerializer(vehiculo)
        return Response(serializer.data)

    def put(self, request, pk):
        vehiculo = obtener_objeto(Vehiculo, pk)
        serializer = VehiculoSerializer(vehiculo, data=request.data)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    def patch(self, request, pk):
        vehiculo = obtener_objeto(Vehiculo, pk)
        serializer = VehiculoSerializer(vehiculo, data=request.data, partial=True)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    def delete(self, request, pk):
        vehiculo = obtener_objeto(Vehiculo, pk)
        return eliminar_objeto(vehiculo)


class OrdenList(APIView):
    def get(self, request):
        ordenes = OrdenTrabajo.objects.select_related(
            'vehiculo__propietario', 'categoria'
        ).order_by('id')

        estado = request.query_params.get('estado')
        if estado:
            ordenes = ordenes.filter(estado=estado.upper())

        serializer = OrdenTrabajoSerializer(ordenes, many=True)
        return Response(serializer.data)

    def post(self, request):
        serializer = OrdenTrabajoSerializer(data=request.data)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class OrdenDetail(APIView):
    def get(self, request, pk):
        orden = obtener_objeto(OrdenTrabajo, pk)
        serializer = OrdenTrabajoSerializer(orden)
        return Response(serializer.data)

    def put(self, request, pk):
        orden = obtener_objeto(OrdenTrabajo, pk)
        serializer = OrdenTrabajoSerializer(orden, data=request.data)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    def patch(self, request, pk):
        orden = obtener_objeto(OrdenTrabajo, pk)
        serializer = OrdenTrabajoSerializer(orden, data=request.data, partial=True)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    def delete(self, request, pk):
        orden = obtener_objeto(OrdenTrabajo, pk)
        return eliminar_objeto(orden)
