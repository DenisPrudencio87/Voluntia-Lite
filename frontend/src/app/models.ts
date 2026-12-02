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
