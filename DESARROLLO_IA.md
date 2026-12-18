# Registro de uso de Inteligencia Artificial

Este documento registra cómo se usó IA durante el desarrollo de la API **RutaSur Fleet & Service**.

## Herramienta utilizada

- **Asistente de programación en modo conversación** (IA), usado como apoyo para revisar código y resolver dudas puntuales sobre los endpoints.

## Contexto previo

Antes de esta evaluación se trabajó con la IA sobre una guía de clases que construía una API de empleados con Django y DRF en cuatro etapas: Django puro con `JsonResponse`, serializadores, vistas con `@api_view` y vistas basadas en clases con `APIView`. Esta API sigue el **mismo estilo**: `ModelSerializer` y vistas `APIView` separadas en *List* (colección) y *Detail* (un registro).

## Instrucciones entregadas a la IA

1. Revisar mi código y ayudar con los métodos **POST, GET, DELETE y PATCH** de las vistas `APIView`.
2. **No implementar JWT**, por indicación del docente.
3. Usar Django con MySQL (administrado en MySQL Workbench).
4. Ayudar a identificar y corregir errores que aparecían al probar los endpoints.

## Qué aportó la IA

| Parte | Aporte de la IA |
|---|---|
| `views.py` | Revisión y corrección de los métodos GET, POST, PUT, PATCH y DELETE en las vistas `APIView` (List y Detail). |
| Errores en endpoints | Diagnóstico y solución de errores al probar POST, GET, DELETE y PATCH: respuestas 400, 404, 405 y 500. |
| `serializers.py` | Apoyo para entender y ajustar las validaciones `validate_<campo>` y `validate` cuando un endpoint devolvía error. |
| `models.py` | Revisión de las relaciones `ForeignKey`, `on_delete` y `related_name` para que los endpoints funcionaran correctamente. |
| `settings.py` | Apoyo con la configuración de DRF para trabajar solo con JSON y la conexión a MySQL con PyMySQL. |
| Pruebas | Apoyo para interpretar los resultados de la colección Postman y corregir los endpoints que fallaban. |

## Problemas detectados y decisiones tomadas

- **Unicidad después de normalizar:** DRF valida que un campo sea único *antes* de que `validate_rut` lo normalice. Así, `17.602.934-k` pasaría el control aunque ya exista `17602934-K`, y la base de datos lanzaría un error 500. Se quitó el validador automático y la unicidad se revisa a mano con el valor ya normalizado. Se hizo lo mismo con la patente y el correo.
- **Eliminar registros protegidos:** borrar una categoría o un vehículo con órdenes asociadas lanza `ProtectedError` (error 500 si no se maneja). Se captura y se responde `400` con un mensaje claro en JSON.
- **Validaciones en PATCH:** en una actualización parcial puede venir solo un campo. En `validate` se completan los datos faltantes con los de la orden existente, para que no se pueda, por ejemplo, finalizar una orden con un diagnóstico corto enviando solo `{"estado": "FINALIZADA"}`.
- **Conector MySQL:** se usa PyMySQL, igual que en clases. Se agregó `cryptography` porque MySQL 8 lo necesita para autenticarse con PyMySQL.
- **Credenciales:** la `SECRET_KEY` y la contraseña de MySQL se leen desde `.env`, que no se sube al repositorio. Se entrega solo `.env.example`.

## Verificación realizada

- Las migraciones se aplicaron sobre un servidor MySQL real y `manage.py check` no reporta problemas.
- Se importó `rutasur_db.sql` en una base vacía y se comprobaron los conteos de datos y los acentos.
- Se ejecutó la colección completa con Newman (el ejecutor de Postman en línea de comandos): **53 peticiones y 93 verificaciones sin fallos**, dos veces seguidas, y la base quedó con sus datos originales.

## Aprendizajes

- La diferencia entre validaciones de campo (`validate_<campo>`) y de objeto (`validate`).
- Cómo `PUT` y `PATCH` (`partial=True`) cambian lo que el serializador espera recibir.
- El efecto de `CASCADE` y `PROTECT` al eliminar registros relacionados.
- La importancia de probar los casos límite: la colección incluye pruebas específicas para los casos de unicidad con datos normalizados y de eliminación protegida, que de otro modo terminarían en errores 500.
- Cómo diagnosticar errores 400, 404, 405 y 500 al probar los métodos POST, GET, DELETE y PATCH de una vista `APIView`.