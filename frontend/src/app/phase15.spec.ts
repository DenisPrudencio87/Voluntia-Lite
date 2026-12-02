import { TestBed } from '@angular/core/testing';
import { provideHttpClient } from '@angular/common/http';
import { provideHttpClientTesting, HttpTestingController } from '@angular/common/http/testing';
import { provideRouter } from '@angular/router';
import { Api } from './api.service';
import { ActivityForm } from './organization.pages';
import { ActivityImage } from './activity-image';
import { RegistrationPage } from './registration.page';
import { ApplicantCard } from './applicant-card';
import { allowedImage } from './form-validators';
import { AdminPage } from './admin.page';

describe('Fase 1.5', () => {
  beforeEach(() =>
    TestBed.configureTestingModule({
      providers: [provideHttpClient(), provideHttpClientTesting(), provideRouter([])],
    }),
  );
  afterEach(() => TestBed.inject(HttpTestingController).verify());
  it('invalida fin anterior o igual de inmediato y bloquea Guardar', () => {
    const fixture = TestBed.createComponent(ActivityForm),
      page = fixture.componentInstance;
    page.form.patchValue({
      titulo: 'Actividad',
      descripcion: 'Texto',
      lugar: 'Huancayo',
      fecha_inicio: '2030-01-01T12:00',
      fecha_fin: '2030-01-01T11:00',
    });
    fixture.detectChanges();
    expect(page.form.hasError('dateOrder')).toBe(true);
    expect(fixture.nativeElement.querySelector('button[type="submit"],form button').disabled).toBe(
      true,
    );
    expect(fixture.nativeElement.textContent).toContain('La fecha y hora de fin');
    page.form.controls.fecha_fin.setValue('2030-01-01T12:00');
    expect(page.form.invalid).toBe(true);
    page.form.controls.fecha_fin.setValue('2030-01-01T12:01');
    expect(page.form.valid).toBe(true);
    expect(page.form.controls.fecha_fin.value > page.form.controls.fecha_inicio.value).toBe(true);
  });
  it('compara hora y minuto dentro del mismo día', () => {
    const page = TestBed.createComponent(ActivityForm).componentInstance;
    page.form.patchValue({ fecha_inicio: '2030-01-01T16:30', fecha_fin: '2030-01-01T16:29' });
    expect(page.form.hasError('dateOrder')).toBe(true);
  });
  it('usa imagen local si el proveedor falla y no envía referrer', () => {
    const api = TestBed.inject(Api);
    api.config.set({
      registro_habilitado: true,
      imagen_hosts: ['images.unsplash.com'],
      version_privacidad: 'local-1.5',
    });
    const fixture = TestBed.createComponent(ActivityImage);
    fixture.componentInstance.url = 'https://images.unsplash.com/photo';
    fixture.detectChanges();
    const img = fixture.nativeElement.querySelector('img') as HTMLImageElement;
    expect(img.getAttribute('referrerpolicy')).toBe('no-referrer');
    expect(img.getAttribute('src')).toContain('images.unsplash.com');
    img.dispatchEvent(new Event('error'));
    fixture.detectChanges();
    expect(img.getAttribute('src')).toBe('/images/categoria-1.svg');
  });
  it('rechaza fuentes inseguras en la vista previa', () => {
    for (const url of [
      'javascript:alert(1)',
      'data:image/png,x',
      'https://localhost/x',
      'https://user:secret@images.unsplash.com/x',
      'https://images.unsplash.com.evil.example/x',
    ])
      expect(allowedImage(url, ['images.unsplash.com'])).toBe(false);
  });
  it('valida registro, ceros iniciales, contraseñas y hasta cinco habilidades', () => {
    const page = TestBed.createComponent(RegistrationPage).componentInstance;
    page.form.patchValue({
      nombre: 'Ana',
      apellidos: 'Persona',
      username: 'nueva',
      password: 'una frase segura',
      password_confirmation: 'otra frase segura',
      dni: String(12).padStart(8, '0'),
      acepta_privacidad: true,
    });
    expect(page.valid()).toBe(false);
    page.form.controls.password_confirmation.setValue('una frase segura');
    expect(page.valid()).toBe(true);
    for (let i = 1; i <= 6; i++) page.toggle(i);
    expect(page.selected().length).toBe(5);
    page.form.controls.dni.setValue('x'.repeat(8));
    expect(page.valid()).toBe(false);
  });
  it('borra DNI y certificado de memoria al cerrar la ficha', () => {
    const page = TestBed.createComponent(ApplicantCard).componentInstance;
    page.dni.set(String(12).padStart(8, '0'));
    page.close();
    expect(page.dni()).toBe(null);
    expect(page.certificate()).toBe(null);
    expect(page.data()).toBe(null);
  });
  it('identifica los campos de organización sin solicitar DNI ni consentimiento de voluntario', () => {
    const page = TestBed.createComponent(RegistrationPage).componentInstance;
    page.kind = 'organizacion';
    page.form.patchValue({
      nombre: 'Ana',
      apellidos: 'Persona',
      username: 'organizacion_nueva',
      password: 'una frase segura',
      password_confirmation: 'una frase segura',
    });
    page.submit();
    expect(page.valid()).toBe(false);
    expect(page.validationMessage()).toBe(
      'Completa el nombre y la descripción de la organización.',
    );
    TestBed.inject(HttpTestingController).expectNone('/api/v1/auth/csrf');
  });
  it('distingue una contraseña no coincidente del DNI al crear una organización', () => {
    const page = TestBed.createComponent(AdminPage).componentInstance;
    page.tab = 'Organizaciones';
    page.form.patchValue({
      nombre: 'Ana',
      apellidos: 'Persona',
      username: 'organizacion_nueva',
      password: 'una frase segura',
      password_confirmation: 'otra frase segura',
      nombre_organizacion: 'Organización nueva',
      descripcion: 'Apoyo comunitario',
    });
    page.create();
    expect(TestBed.inject(Api).message()).toBe('Las contraseñas no coinciden.');
    TestBed.inject(HttpTestingController).expectNone('/api/v1/auth/csrf');
  });
});
