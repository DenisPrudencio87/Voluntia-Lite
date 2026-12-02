# Matriz de rúbrica

Fuente: Evaluación final, semana 16, PDF local leído. Seis criterios de 0/2/3/4 puntos; máximo bruto 24 sin conversión asumida.

## Estado actualizado tras auditoría 2.5

|Criterio|Evidencia observada|Pendiente / límite|
|---|---|---|
|Frontend/backend|Angular/FastAPI; identidades de tres roles y23 objetivos locales comprobados; Open-Meteo disponible true; etiqueta de indicador aclarada|No implica accesibilidad ni conformidad legal integral|
|Base de datos|0002, diez tablas, 3FN, tres funciones; conteos independientes de ocho indicadores; sin reset|No se cambia alcance ni se usan bases externas|
|Integración/despliegue/versiones|Rama de auditoría y commits locales; entorno 8517 separado de 8000; CI preparada|GitHub Actions real, PR y despliegue todavía no ejecutados|
|Usuarios|Instrumentos documentados|Encuestas, entrevistas y observación humana siguen pendientes; capturas automatizadas no las sustituyen|
|Pruebas|Histórico62 Pytest/11 Angular/45 responsive; ampliación23 TestSprite (10 Pass,7 Failed,6 Blocked),23 objetivos locales consolidados; matrices específicas y 36 vídeos originales|Assertions débiles del proveedor conservadas como limitación; no sumar repeticiones como casos nuevos|
|Informe|Auditoría, esperado/obtenido específico, persistencia, índices por rol y código redactado|Faltan evidencia humana y futura validación de publicación; no se asigna nota automática|

Detalle verificable: [auditoría](evidencias/fase2.5/INFORME_AUDITORIA.md), [matriz de casos](evidencias/fase2.5/MATRIZ_CASOS_PRUEBA.csv) e [índice audiovisual](evidencias/fase2.5/EVIDENCIAS_POR_ROL.md). Las once pruebas Angular se reiteraron para la etiqueta y no se contabilizan dos veces. La tabla siguiente conserva el estado inicial como registro histórico.

|Criterio|Evidencia prevista|Estado inicial|
|---|---|---|
|Frontend/backend|Angular, FastAPI, responsive, Open-Meteo|Implementado; integración HTTP probada; revisión visual pendiente|
|Base de datos|10 tablas, 3FN, 3 funciones, ER|0002 aditiva; preservación verificada; identidad cifrada; ER/diccionario reales actualizados|
|Integración/despliegue/versiones|CI, ramas/commits, PR, URL|Docker local probado; CI preparado; PR/URL pública diferidos|
|Usuarios|Encuesta, entrevista, observación, Persona, HEART|Aplicación humana pendiente|
|Pruebas|Casos, entradas, esperado/obtenido, errores y evidencias|Fase 1.5: 62 backend Windows/Linux, 9 Angular, 36 comprobaciones HTTP funcionales y 45 lecturas de regresión; TestSprite excluido; visual pendiente por falta de navegador conectado|
|Informe|Todos los apartados, 5 referencias APA7, anexos|Borrador con referencias técnicas e instrumentos; faltan evidencias humanas, prototipos/capturas y despliegue|

Sustentación obligatoria; dominio del código debe demostrarse. No se atribuye una nota automática.
