export type Role = 'administrador' | 'organizacion' | 'voluntario';
export interface User {
  id_usuario: number;
  username: string;
  nombre: string;
  apellidos: string;
  rol: Role;
  activo: boolean;
}
export interface Category {
  id_categoria: number;
  nombre: string;
}
export interface Activity {
  id_actividad: number;
  id_categoria: number;
  titulo: string;
  descripcion: string;
  organizacion: string;
  categoria: string;
  lugar: string;
  fecha_inicio: string;
  fecha_fin: string;
  cupo_maximo: number;
  cupos_disponibles: number;
  aire_libre: boolean;
  estado: string;
  imagen_url: string | null;
}
export interface Enrollment {
  id_inscripcion: number;
  id_actividad: number;
  titulo: string;
  organizacion: string;
  fecha_inicio: string;
  fecha_fin: string;
  estado: string;
  estado_actividad: string;
  nombre: string;
  apellidos: string;
  activo: boolean;
  asistio: boolean | null;
  id_certificado: number | null;
  codigo_verificacion: string | null;
  fecha_emision: string | null;
}
export interface Certificate {
  id_certificado: number;
  codigo_verificacion: string;
  nombre: string;
  apellidos: string;
  titulo: string;
  organizacion: string;
  fecha_inicio: string;
  fecha_emision: string;
}
export interface Organization {
  id_organizacion: number;
  nombre: string;
  descripcion: string;
  estado: string;
  username: string;
  responsable: string;
  apellidos: string;
  activo: boolean;
}
export interface Weather {
  disponible: boolean;
  mensaje: string;
  fecha: string;
  temperature_2m_max: number;
  temperature_2m_min: number;
  precipitation_probability_max: number;
  weather_code: number;
}
export interface Skill {
  id_habilidad: number;
  nombre: string;
  activo?: boolean;
}
export interface VolunteerProfile extends User {
  descripcion: string;
  habilidades: Skill[];
  dni_enmascarado: string | null;
  tiene_dni: boolean;
  perfil_completo: boolean;
  proximo_cambio_nombre: string;
  puede_cambiar_nombre: boolean;
}
export interface Applicant {
  id_usuario: number;
  username: string;
  nombre: string;
  apellidos: string;
  descripcion: string;
  dni_enmascarado: string | null;
  habilidades: Skill[];
  participaciones: number;
  certificados: number;
  inasistencias: number;
  estado_inscripcion: string;
  certificados_obtenidos: Certificate[];
}
export interface PublicConfig {
  registro_habilitado: boolean;
  imagen_hosts: string[];
  version_privacidad: string;
}
