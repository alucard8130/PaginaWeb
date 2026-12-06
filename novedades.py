"""Novedades de GESAC que se muestran en la barra de avisos y en /novedades.

Para publicar una nueva, agrégala AL PRINCIPIO de la lista. El `id` debe ser único:
el aviso de la barra se vuelve a mostrar a quien ya lo cerró solo cuando cambia el id
de la primera novedad."""

NOVEDADES = [
    {
        "id": "portal-empleado",
        "fecha": "Diciembre 2026",
        "etiqueta": "Nómina",
        "titulo": "Portal del empleado: vacaciones, permisos y préstamos desde el celular",
        "resumen": "Cada empleado consulta sus días de vacaciones (los que le corresponden, los usados y los disponibles) y solicita vacaciones, permisos o préstamos con el mismo link de su checador, sin instalar nada. La empresa autoriza desde GESAC y el sistema avisa de lo pendiente.",
        "url": "/gestor_administrativo",
    },
    {
        "id": "checador-reforma",
        "fecha": "Diciembre 2026",
        "etiqueta": "Reloj checador",
        "titulo": "Reloj checador alineado a la reforma de jornada 2026–2030",
        "resumen": "Control de jornada semanal contra la jornada legal vigente (48 h en 2026, bajando a 40 h en 2030), alertas al rebasar los topes de horas extra y separación de horas extra al doble y al triple, listo para enviar al contador.",
        "url": "/gestor_administrativo",
    },
    {
        "id": "vacaciones-pdf",
        "fecha": "Diciembre 2026",
        "etiqueta": "Nómina",
        "titulo": "Vacaciones con fecha final automática, validación de saldo y formatos PDF profesionales",
        "resumen": "Al capturar vacaciones, GESAC calcula la fecha final sin contar descansos ni festivos, valida contra los días que realmente le corresponden al empleado y genera la solicitud en PDF lista para firmar. Los permisos y préstamos usan el mismo formato.",
        "url": "/gestor_administrativo",
    },
    {
        "id": "planes-ilimitadas",
        "fecha": "Diciembre 2026",
        "etiqueta": "Planes",
        "titulo": "Propiedades ilimitadas en Plus y en Premium",
        "resumen": "Los dos planes incluyen unidades (propiedades) ilimitadas. La diferencia está en las funciones: Premium suma pagos en línea, facturación, asistente con IA, reloj checador y más.",
        "url": "/gestor_administrativo",
    },
]
