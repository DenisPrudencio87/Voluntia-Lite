import { inject } from '@angular/core';
import { Routes, CanActivateFn, Router } from '@angular/router';
import { Api } from './api.service';
export const roleGuard: CanActivateFn = (route) => {
  const api = inject(Api);
  const router = inject(Router);
  return api.user()?.rol === route.data['role'] ? true : router.parseUrl('/acceso');
};
export const routes: Routes = [
  {
    path: 'registro',
    loadComponent: () => import('./registration.page').then((m) => m.RegistrationPage),
  },
  {
    path: 'privacidad',
    loadComponent: () => import('./registration.page').then((m) => m.PrivacyPage),
  },
  {
    path: '',
    loadComponent: () => import('./public.pages').then((m) => m.PublicPage),
    pathMatch: 'full',
  },
  { path: 'actividades', loadComponent: () => import('./public.pages').then((m) => m.PublicPage) },
  {
    path: 'actividades/:id',
    loadComponent: () => import('./public.pages').then((m) => m.DetailPage),
  },
  { path: 'acceso', loadComponent: () => import('./public.pages').then((m) => m.LoginPage) },
  {
    path: 'verificar-certificado',
    loadComponent: () => import('./public.pages').then((m) => m.VerifyPage),
  },
  {
    path: 'panel/voluntario',
    loadComponent: () => import('./volunteer.page').then((m) => m.VolunteerPage),
    canActivate: [roleGuard],
    data: { role: 'voluntario' },
  },
  {
    path: 'panel/organizacion',
    loadComponent: () => import('./organization.pages').then((m) => m.OrganizationPage),
    canActivate: [roleGuard],
    data: { role: 'organizacion' },
  },
  {
    path: 'panel/organizacion/actividad/:id',
    loadComponent: () => import('./organization.pages').then((m) => m.ManagePage),
    canActivate: [roleGuard],
    data: { role: 'organizacion' },
  },
  {
    path: 'panel/admin',
    loadComponent: () => import('./admin.page').then((m) => m.AdminPage),
    canActivate: [roleGuard],
    data: { role: 'administrador' },
  },
  { path: 'panel', redirectTo: 'acceso', pathMatch: 'full' },
  { path: '**', redirectTo: '' },
];
