from django.contrib import admin

from taller.models import CategoriaServicio, Cliente, OrdenTrabajo, Vehiculo

admin.site.register(Cliente)
admin.site.register(CategoriaServicio)
admin.site.register(Vehiculo)
admin.site.register(OrdenTrabajo)
