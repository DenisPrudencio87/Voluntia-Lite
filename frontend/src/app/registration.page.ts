import { Component, OnInit, inject, signal } from '@angular/core';
import { FormBuilder, ReactiveFormsModule, Validators } from '@angular/forms';
import { Router, RouterLink } from '@angular/router';
import { Api } from './api.service';
import { Skill } from './models';
import { matchingPasswords } from './form-validators';

@Component({
  standalone: true,
  imports: [ReactiveFormsModule, RouterLink],
  template: ` <section class="panel registration-panel mx-auto">
    <p class="eyebrow">SUMA TU TIEMPO Y TALENTO</p>
    <h1>Únete a Voluntia</h1>
    @if (!api.config().registro_habilitado) {
      <p>
        El registro de nuevas cuentas no está disponible por el momento. Contacta al administrador.
      </p>
    } @else {
      <div class="d-flex gap-2 my-4" role="group" aria-label="Tipo de cuenta">
        <button
          class="btn"
          [class.btn-primary]="kind === 'voluntario'"
          [class.btn-outline-primary]="kind !== 'voluntario'"
          (click)="kind = 'voluntario'"
        >
          Soy voluntario</button
        ><button
          class="btn"
          [class.btn-primary]="kind === 'organizacion'"
          [class.btn-outline-primary]="kind !== 'organizacion'"
          (click)="kind = 'organizacion'"
        >
          Represento una organización
        </button>
      </div>
      <form [formGroup]="form" (ngSubmit)="submit()" class="row g-3">
        <div class="col-md-6">
          <label for="reg-name" class="form-label"
            >Nombres{{ kind === 'organizacion' ? ' del responsable' : '' }}</label
          ><input
            id="reg-name"
            class="form-control"
            formControlName="nombre"
            maxlength="100"
            autocomplete="given-name"
          />
        </div>
        <div class="col-md-6">
          <label for="reg-surname" class="form-label">Apellidos</label
          ><input
            id="reg-surname"
            class="form-control"
            formControlName="apellidos"
            maxlength="100"
            autocomplete="family-name"
          />
        </div>
        <div class="col-12">
          <label for="reg-user" class="form-label">Nombre de usuario</label
          ><input
            id="reg-user"
            class="form-control"
            formControlName="username"
            minlength="4"
            maxlength="40"
            autocomplete="username"
          /><small>4 a 40 letras, números o guion bajo. Se guardará en minúsculas.</small>
        </div>
        <div class="col-md-6">
          <label for="reg-pass" class="form-label">Contraseña</label
          ><input
            id="reg-pass"
            type="password"
            class="form-control"
            formControlName="password"
            autocomplete="new-password"
            maxlength="128"
          /><small>Al menos 12 caracteres. Puedes usar una frase.</small>
        </div>
        <div class="col-md-6">
          <label for="reg-confirm" class="form-label">Confirmar contraseña</label
          ><input
            id="reg-confirm"
            type="password"
            class="form-control"
            formControlName="password_confirmation"
            autocomplete="new-password"
            maxlength="128"
          />
        </div>
        @if (form.hasError('passwordMismatch') && form.controls.password_confirmation.dirty) {
          <p role="alert" class="text-danger">Las contraseñas no coinciden.</p>
        }
        @if (kind === 'voluntario') {
          <div class="col-md-6">
            <label for="reg-dni" class="form-label">DNI</label
            ><input
              id="reg-dni"
              class="form-control"
              formControlName="dni"
              inputmode="numeric"
              maxlength="8"
              autocomplete="off"
            /><small>Exactamente ocho dígitos.</small>
          </div>
          <div class="col-12">
            <label for="reg-description" class="form-label">Sobre ti (opcional)</label
            ><textarea
              id="reg-description"
              class="form-control"
              formControlName="descripcion_personal"
              maxlength="300"
              rows="3"
            ></textarea>
          </div>
          <fieldset class="col-12">
            <legend class="h5">Habilidades declaradas (opcional, hasta cinco)</legend>
            <div class="row g-2">
              @for (s of skills(); track s.id_habilidad) {
                <label class="col-sm-6 col-lg-4"
                  ><input
                    type="checkbox"
                    class="form-check-input me-2"
                    [checked]="selected().includes(s.id_habilidad)"
                    [disabled]="selected().length >= 5 && !selected().includes(s.id_habilidad)"
                    (change)="toggle(s.id_habilidad)"
                  />{{ s.nombre }}</label
                >
              }
            </div>
          </fieldset>
          <div class="col-12">
            <label class="form-check"
              ><input
                type="checkbox"
                class="form-check-input"
                formControlName="acepta_privacidad"
              />
              He leído y acepto el
              <a routerLink="/privacidad" target="_blank" rel="noopener">aviso de privacidad</a>.
              Comprendo qué datos podrá consultar una organización a la que postule.</label
            >
          </div>
        } @else {
          <div class="col-12">
            <label for="reg-org" class="form-label">Nombre de organización</label
            ><input
              id="reg-org"
              class="form-control"
              formControlName="nombre_organizacion"
              maxlength="150"
            />
          </div>
          <div class="col-12">
            <label for="reg-org-description" class="form-label"
              >Descripción de la organización</label
            ><textarea
              id="reg-org-description"
              class="form-control"
              formControlName="descripcion_organizacion"
              maxlength="3000"
              rows="3"
            ></textarea>
          </div>
          <p>
            La organización quedará pendiente de aprobación interna. Esta aprobación no constituye
            una verificación legal.
          </p>
        }
        @if (attempted && !valid()) {
          <p role="alert" class="text-danger">
            {{ validationMessage() }}
          </p>
        }
        <div class="col-12">
          <button class="btn btn-primary" [disabled]="api.busy()">
            {{ kind === 'voluntario' ? 'Crear cuenta' : 'Solicitar registro de organización' }}
          </button>
        </div>
      </form>
    }
    <p class="mt-4 mb-0">¿Ya tienes una cuenta? <a routerLink="/acceso">Iniciar sesión</a></p>
  </section>`,
})
export class RegistrationPage implements OnInit {
  api = inject(Api);
  fb = inject(FormBuilder);
  router = inject(Router);
  kind: 'voluntario' | 'organizacion' = 'voluntario';
  attempted = false;
  skills = signal<Skill[]>([]);
  selected = signal<number[]>([]);
  form = this.fb.nonNullable.group(
    {
      nombre: ['', [Validators.required, Validators.maxLength(100)]],
      apellidos: ['', [Validators.required, Validators.maxLength(100)]],
      username: ['', [Validators.required, Validators.pattern(/^[a-zA-Z0-9_]{4,40}$/)]],
      password: ['', [Validators.required, Validators.minLength(12), Validators.maxLength(128)]],
      password_confirmation: [
        '',
        [Validators.required, Validators.minLength(12), Validators.maxLength(128)],
      ],
      dni: [''],
      descripcion_personal: [''],
      acepta_privacidad: [false],
      nombre_organizacion: [''],
      descripcion_organizacion: [''],
    },
    { validators: matchingPasswords },
  );
  ngOnInit() {
    void this.api.perform(async () => this.skills.set(await this.api.get('/habilidades')));
  }
  toggle(id: number) {
    this.selected.update((values) =>
      values.includes(id)
        ? values.filter((v) => v !== id)
        : values.length < 5
          ? [...values, id]
          : values,
    );
  }
  valid() {
    const v = this.form.getRawValue();
    return (
      this.form.valid &&
      !!v.nombre.trim() &&
      !!v.apellidos.trim() &&
      (this.kind === 'voluntario'
        ? /^[0-9]{8}$/.test(v.dni) && v.acepta_privacidad
        : !!v.nombre_organizacion.trim() && !!v.descripcion_organizacion.trim())
    );
  }
  validationMessage() {
    const v = this.form.getRawValue();
    if (!v.nombre.trim() || !v.apellidos.trim()) return 'Completa tus nombres y apellidos.';
    if (this.form.controls.username.invalid)
      return 'El nombre de usuario debe tener entre 4 y 40 letras, números o guiones bajos.';
    if (this.form.controls.password.invalid || this.form.controls.password_confirmation.invalid)
      return 'Escribe y confirma una contraseña de entre 12 y 128 caracteres.';
    if (this.form.hasError('passwordMismatch')) return 'Las contraseñas no coinciden.';
    if (this.kind === 'organizacion')
      return 'Completa el nombre y la descripción de la organización.';
    if (!/^[0-9]{8}$/.test(v.dni)) return 'El DNI debe contener exactamente ocho dígitos.';
    return 'Lee y acepta el aviso de privacidad para crear tu cuenta.';
  }
  submit() {
    this.attempted = true;
    this.form.markAllAsTouched();
    if (!this.valid()) return;
    const v = this.form.getRawValue();
    const common = {
      nombre: v.nombre,
      apellidos: v.apellidos,
      username: v.username,
      password: v.password,
      password_confirmation: v.password_confirmation,
    };
    const data =
      this.kind === 'voluntario'
        ? {
            ...common,
            dni: v.dni,
            descripcion: v.descripcion_personal,
            habilidades: this.selected(),
            acepta_privacidad: v.acepta_privacidad,
          }
        : {
            ...common,
            nombre_organizacion: v.nombre_organizacion,
            descripcion: v.descripcion_organizacion,
          };
    void this.api.perform(async () => {
      await this.api.change('POST', '/auth/registro/' + this.kind, data);
      this.form.reset();
      this.selected.set([]);
      await this.router.navigateByUrl('/acceso');
    }, 'Solicitud recibida. Continúa en acceso; si no puedes ingresar, contacta al administrador.');
  }
}

@Component({
  standalone: true,
  imports: [RouterLink],
  template: `<article class="panel registration-panel mx-auto">
    <p class="eyebrow">TUS DATOS, CON CLARIDAD</p>
    <h1>Aviso de privacidad</h1>
    <p>Conoce cómo se utiliza y protege tu información al participar en Voluntia.</p>
    <p>
      Registra únicamente información que te pertenezca y no compartas datos personales de terceros
      sin su autorización. La plataforma no verifica legalmente la identidad ni acredita las
      habilidades declaradas.
    </p>
    <h2 class="h4">Datos y finalidad</h2>
    <p>
      Guardamos nombres, apellidos, nombre de usuario y contraseña protegida para gestionar la
      cuenta. El DNI se cifra y su huella privada permite evitar registros repetidos; no se publica.
      La descripción y hasta cinco habilidades son opcionales y ayudan a presentar tu postulación.
    </p>
    <h2 class="h4">Quién puede consultar tu información</h2>
    <p>
      Una organización aprobada a cuya actividad postules podrá consultar tu perfil, experiencia y
      certificados, incluidos los emitidos por otras organizaciones. El DNI aparece oculto
      parcialmente; su consulta completa requiere una acción explícita y autorización del servidor.
      Este acceso ampliado termina al rechazar o cancelar la inscripción, cancelar o finalizar la
      actividad o alcanzar su fecha de fin. La organización conserva los registros de su propia
      actividad.
    </p>
    <p>
      Los certificados públicos solo muestran actividad, organización y emisión. El nombre completo
      aparece únicamente en consultas privadas autorizadas. Los nombres actuales se reflejan en tus
      certificados.
    </p>
    <h2 class="h4">Corrección y conservación</h2>
    <p>
      Puedes editar tu descripción y habilidades, y cambiar tus nombres cada 60 días. Para corregir
      tu nombre de usuario o DNI, contacta al administrador por un canal privado, explica el error y
      acredita la titularidad de la cuenta. La solicitud requiere revisión y autorización; el panel
      administrativo no ofrece acceso rutinario al DNI completo.
    </p>
    <p>
      Conservamos los registros de participación para mantener la coherencia de las inscripciones,
      asistencias y certificados. Para consultas sobre el acceso, la corrección o el tratamiento de
      tus datos, contacta al administrador por el canal de atención acordado. No envíes tu DNI ni
      contraseñas mediante publicaciones o mensajes públicos.
    </p>
    <a routerLink="/registro">Volver al registro</a>
  </article>`,
})
export class PrivacyPage {}
