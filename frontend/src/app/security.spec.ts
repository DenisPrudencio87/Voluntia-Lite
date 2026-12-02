import { TestBed } from '@angular/core/testing';
import { provideHttpClient } from '@angular/common/http';
import { provideHttpClientTesting, HttpTestingController } from '@angular/common/http/testing';
import {
  provideRouter,
  ActivatedRouteSnapshot,
  RouterStateSnapshot,
  UrlTree,
} from '@angular/router';
import { Api } from './api.service';
import { roleGuard } from './app.routes';
import { LoginPage } from './public.pages';

describe('Sesión y autorización del frontend', () => {
  beforeEach(() =>
    TestBed.configureTestingModule({
      providers: [provideHttpClient(), provideHttpClientTesting(), provideRouter([])],
    }),
  );
  afterEach(() => TestBed.inject(HttpTestingController).verify());
  it('obtiene CSRF y lo envía en la mutación relativa', async () => {
    const api = TestBed.inject(Api);
    const http = TestBed.inject(HttpTestingController);
    const result = api.change('POST', '/auth/login', {
      username: 'voluntario',
      password: 'Testing1234',
    });
    http.expectOne('/api/v1/auth/csrf').flush({ csrf_token: 'signed-token' });
    await Promise.resolve();
    const mutation = http.expectOne('/api/v1/auth/login');
    expect(mutation.request.headers.get('X-CSRF-Token')).toBe('signed-token');
    expect(mutation.request.method).toBe('POST');
    mutation.flush({ id_usuario: 1 });
    await result;
  });
  it('bloquea navegación de otro rol y permite el correcto', () => {
    const api = TestBed.inject(Api);
    const route = { data: { role: 'administrador' } } as unknown as ActivatedRouteSnapshot;
    const guard = () =>
      TestBed.runInInjectionContext(() => roleGuard(route, {} as RouterStateSnapshot));
    expect(guard() instanceof UrlTree).toBe(true);
    api.user.set({
      id_usuario: 1,
      username: 'admin',
      nombre: 'A',
      apellidos: 'B',
      rol: 'administrador',
      activo: true,
    });
    expect(guard()).toBe(true);
  });
  it('no envía un formulario de acceso vacío', () => {
    const fixture = TestBed.createComponent(LoginPage);
    fixture.componentInstance.submit();
    expect(fixture.componentInstance.form.invalid).toBe(true);
    TestBed.inject(HttpTestingController).expectNone('/api/v1/auth/csrf');
  });
});
