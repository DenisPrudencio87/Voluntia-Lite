# Navegación vigente

```mermaid
flowchart TD
 Inicio[/Inicio/] --> Catalogo[/actividades/]
 Inicio --> Acceso[/acceso/]
 Inicio --> Registro[/registro/]
 Registro --> Aviso[/privacidad/]
 Registro -->|registro satisfactorio| Acceso
 Catalogo --> Detalle[/actividades/:id/]
 Acceso --> Voluntario[/panel/voluntario/]
 Acceso --> Organizacion[/panel/organizacion/]
 Acceso --> Admin[/panel/admin/]
 Voluntario --> Perfil[Mi perfil: identidad, descripción, habilidades y plazo]
 Voluntario --> Certificados[Mis certificados]
 Organizacion --> Gestor[/panel/organizacion/actividad/:id/]
 Gestor --> Ficha[Ficha integrada del postulante autorizado]
 Ficha --> DNI[Acción explícita: mostrar DNI y ocultarlo]
 Ficha --> Experiencia[Certificados privados autorizados]
 Inicio --> Verificar[/verificar-certificado/]
```

Secciones y fichas se integran en los paneles existentes, sin rutas globales de voluntarios. Registro y su enlace público solo se ofrecen si están habilitados. Guards conservan tres roles; la aprobación y propiedad se vuelven a validar en FastAPI.
Flujo: registro → acceso → aprobación de organización / perfil de voluntario completo → publicar → postular → consulta autorizada y aceptación → asistencia → finalizar → certificado. La ficha ampliada se cierra antes o al llegar fecha_fin, aunque aún falte cierre administrativo.
Prototipos de estructura afectados: prototipos/fase15.html. Son wireframes de referencia, no capturas de una interfaz visualmente comprobada.
