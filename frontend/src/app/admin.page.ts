import { Component, OnInit, inject, signal } from '@angular/core';
import { CommonModule } from '@angular/common';
import { FormBuilder, ReactiveFormsModule, Validators } from '@angular/forms';
import { Api } from './api.service';
import { Activity, Organization, User, Skill } from './models';
import { State } from './shared';

@Component({
  standalone: true,
  imports: [CommonModule, ReactiveFormsModule, State],
  template: ` <p class="eyebrow">ADMINISTRACIÓN</p>
    <h1>Una comunidad en acción.</h1>
    <p class="text-secondary">Supervisa las cuentas, organizaciones y actividades de Voluntia.</p>
    <nav class="nav nav-pills gap-2 my-4" aria-label="Secciones administrador">
      @for (t of tabs; track t) {
        <button class="nav-link" [class.active]="tab === t" (click)="tab = t; creating = false">
          {{ t }}
        </button>
      }
    </nav>
    @if (tab === 'Resumen') {
      <div class="row g-3">
        @for (s of stats() | keyvalue; track s.key) {
          <div class="col-6 col-lg-3">
            <div class="stat">
              <strong>{{ s.value }}</strong
              ><span>{{
                s.key === 'organizaciones'
                  ? 'Organizaciones habilitadas'
                  : s.key.replaceAll('_', ' ')
              }}</span>
            </div>
          </div>
        }
      </div>
      <p class="small text-secondary mt-3">
        Las organizaciones habilitadas tienen aprobación y un responsable activo.
      </p>
    }
    @if (tab === 'Usuarios' || tab === 'Organizaciones') {
      <div class="d-flex flex-wrap justify-content-between gap-3 mb-3">
        <h2>{{ tab }}</h2>
        <button class="btn btn-primary" (click)="creating = !creating">
          {{
            creating
              ? 'Cerrar formulario'
              : tab === 'Usuarios'
                ? 'Crear voluntario'
                : 'Crear organización'
          }}
        </button>
      </div>
      @if (creating) {
        <section class="panel mb-4">
          <form [formGroup]="form" (ngSubmit)="create()" class="row g-3">
            <div class="col-md-6">
              <label for="first" class="form-label"
                >Nombre del {{ tab === 'Usuarios' ? 'voluntario' : 'responsable' }}</label
              ><input id="first" class="form-control" formControlName="nombre" maxlength="100" />
            </div>
            <div class="col-md-6">
              <label for="last" class="form-label">Apellidos</label
              ><input id="last" class="form-control" formControlName="apellidos" maxlength="100" />
            </div>
            <div class="col-md-6">
              <label for="newuser" class="form-label">Usuario (letras, números y guion bajo)</label
              ><input
                id="newuser"
                class="form-control"
                formControlName="username"
                autocomplete="off"
                maxlength="40"
              />
            </div>
            <div class="col-md-6">
              <label for="newpassword" class="form-label"
                >Contraseña inicial (12 a 128 caracteres)</label
              ><input
                id="newpassword"
                type="password"
                class="form-control"
                formControlName="password"
                autocomplete="new-password"
                maxlength="128"
              />
            </div>
            <div class="col-md-6">
              <label for="admin-confirm" class="form-label">Confirmar contraseña</label
              ><input
                id="admin-confirm"
                type="password"
                class="form-control"
                formControlName="password_confirmation"
                autocomplete="new-password"
                maxlength="128"
              />
            </div>
            @if (tab === 'Usuarios') {
              <div class="col-md-6">
                <label for="admin-dni" class="form-label">DNI (8 dígitos)</label
                ><input
                  id="admin-dni"
                  class="form-control"
                  formControlName="dni"
                  inputmode="numeric"
                  maxlength="8"
                  autocomplete="off"
                />
              </div>
              <div class="col-12">
                <label for="admin-bio" class="form-label">Descripción personal (opcional)</label
                ><textarea
                  id="admin-bio"
                  class="form-control"
                  formControlName="descripcion_personal"
                  maxlength="300"
                ></textarea>
              </div>
              <fieldset class="col-12">
                <legend class="h5">Habilidades declaradas (hasta cinco)</legend>
                <div class="row g-2">
                  @for (s of skills(); track s.id_habilidad) {
                    <label class="col-sm-6"
                      ><input
                        type="checkbox"
                        class="form-check-input me-2"
                        [checked]="selectedSkills().includes(s.id_habilidad)"
                        [disabled]="
                          selectedSkills().length >= 5 && !selectedSkills().includes(s.id_habilidad)
                        "
                        (change)="toggleSkill(s.id_habilidad)"
                      />{{ s.nombre }}</label
                    >
                  }
                </div>
              </fieldset>
              <p class="text-secondary">
                La aceptación de privacidad corresponde al voluntario. Deberá aceptarla al ingresar
                antes de realizar nuevas inscripciones.
              </p>
            }
            @if (tab === 'Organizaciones') {
              <div class="col-md-6">
                <label for="orgname" class="form-label">Nombre de organización</label
                ><input
                  id="orgname"
                  class="form-control"
                  formControlName="nombre_organizacion"
                  maxlength="150"
                />
              </div>
              <div class="col-md-6">
                <label for="orgdesc" class="form-label">Descripción</label
                ><textarea
                  id="orgdesc"
                  class="form-control"
                  formControlName="descripcion"
                  maxlength="3000"
                ></textarea>
              </div>
            }
            @if (form.invalid && form.touched) {
              <p class="text-danger">Revise nombre, apellidos, formato del usuario y contraseña.</p>
            }
            <div class="col-12">
              <button class="btn btn-primary" [disabled]="api.busy()">
                Crear {{ tab === 'Usuarios' ? 'voluntario' : 'organización pendiente' }}
              </button>
            </div>
          </form>
        </section>
      }
    }
    @if (tab === 'Usuarios') {
      <section class="panel">
        <form [formGroup]="userFilters" (ngSubmit)="filterUsers()" class="row g-3 mb-3">
          <div class="col-md-6">
            <label for="uq" class="form-label">Buscar usuario o nombre</label
            ><input id="uq" class="form-control" formControlName="q" />
          </div>
          <div class="col-md-4">
            <label for="role" class="form-label">Rol</label
            ><select id="role" class="form-select" formControlName="rol">
              <option value="">Todos</option>
              <option>voluntario</option>
              <option>organizacion</option>
              <option>administrador</option>
            </select>
          </div>
          <div class="col-md-2 d-flex align-items-end">
            <button class="btn btn-outline-primary">Filtrar</button>
          </div>
        </form>
        <div class="table-responsive">
          <table class="table align-middle">
            <thead>
              <tr>
                <th>Usuario</th>
                <th>Nombre</th>
                <th>Rol</th>
                <th>Estado</th>
                <th>Acción</th>
              </tr>
            </thead>
            <tbody>
              @for (u of users(); track u.id_usuario) {
                <tr>
                  <td>{{ u.username }}</td>
                  <td>{{ u.nombre }} {{ u.apellidos }}</td>
                  <td>{{ u.rol }}</td>
                  <td>{{ u.activo ? 'Activo' : 'Suspendido' }}</td>
                  <td>
                    <button
                      class="btn btn-outline-secondary btn-sm"
                      [disabled]="api.busy() || u.id_usuario === api.user()?.id_usuario"
                      (click)="active(u)"
                    >
                      {{ u.activo ? 'Suspender' : 'Activar' }}
                    </button>
                  </td>
                </tr>
              }
            </tbody>
          </table>
        </div>
      </section>
    }
    @if (tab === 'Organizaciones') {
      <section class="panel">
        <div class="table-responsive">
          <table class="table align-middle">
            <thead>
              <tr>
                <th>Organización</th>
                <th>Responsable</th>
                <th>Estado</th>
                <th>Decisión administrativa</th>
              </tr>
            </thead>
            <tbody>
              @for (o of organizations(); track o.id_organizacion) {
                <tr>
                  <td>{{ o.nombre }}</td>
                  <td>
                    {{ o.responsable }} {{ o.apellidos }}
                    <div class="text-secondary">{{ o.username }}</div>
                  </td>
                  <td><app-state [value]="o.estado" /></td>
                  <td>
                    <div class="d-flex flex-wrap gap-2">
                      @for (state of orgStates; track state) {
                        @if (state !== o.estado) {
                          <button
                            class="btn btn-outline-primary btn-sm"
                            [disabled]="api.busy()"
                            (click)="orgState(o, state)"
                          >
                            {{
                              state === 'aprobada'
                                ? 'Aprobar'
                                : state === 'rechazada'
                                  ? 'Rechazar'
                                  : 'Suspender'
                            }}
                          </button>
                        }
                      }
                    </div>
                  </td>
                </tr>
              }
            </tbody>
          </table>
        </div>
        <p class="small text-secondary">
          La aprobación habilita la participación de la organización en Voluntia; no constituye una
          certificación legal.
        </p>
      </section>
    }
    @if (tab === 'Actividades') {
      <section class="panel">
        <h2>Todas las actividades</h2>
        <form
          [formGroup]="activityFilters"
          (ngSubmit)="filterActivities()"
          class="d-flex flex-wrap align-items-end gap-3 mb-3"
        >
          <div>
            <label for="astate" class="form-label">Estado</label
            ><select id="astate" class="form-select" formControlName="estado">
              <option value="">Todos</option>
              <option>borrador</option>
              <option>publicada</option>
              <option>finalizada</option>
              <option>cancelada</option>
            </select>
          </div>
          <button class="btn btn-outline-primary">Filtrar</button>
        </form>
        <div class="table-responsive">
          <table class="table align-middle">
            <thead>
              <tr>
                <th>Actividad</th>
                <th>Organización</th>
                <th>Fecha</th>
                <th>Estado</th>
                <th>Acción</th>
              </tr>
            </thead>
            <tbody>
              @for (a of activities(); track a.id_actividad) {
                <tr>
                  <td>{{ a.titulo }}</td>
                  <td>{{ a.organizacion }}</td>
                  <td>{{ a.fecha_inicio | date: 'dd/MM/yyyy' : '-0500' }}</td>
                  <td><app-state [value]="a.estado" /></td>
                  <td>
                    @if (canCancel(a)) {
                      <button
                        class="btn btn-outline-danger btn-sm"
                        [disabled]="api.busy()"
                        (click)="cancel(a)"
                      >
                        Cancelar
                      </button>
                    }
                  </td>
                </tr>
              }
            </tbody>
          </table>
        </div>
      </section>
    }`,
})
export class AdminPage implements OnInit {
  api = inject(Api);
  fb = inject(FormBuilder);
  tabs = ['Resumen', 'Usuarios', 'Organizaciones', 'Actividades'];
  tab = this.tabs[0];
  creating = false;
  orgStates = ['aprobada', 'rechazada', 'suspendida'];
  stats = signal<Record<string, number>>({});
  users = signal<User[]>([]);
  organizations = signal<Organization[]>([]);
  activities = signal<Activity[]>([]);
  skills = signal<Skill[]>([]);
  selectedSkills = signal<number[]>([]);
  form = this.fb.nonNullable.group({
    nombre: ['', Validators.required],
    apellidos: ['', Validators.required],
    username: ['', [Validators.required, Validators.pattern(/^[a-zA-Z0-9_]{4,40}$/)]],
    password: ['', [Validators.required, Validators.minLength(12)]],
    password_confirmation: ['', Validators.required],
    dni: [''],
    descripcion_personal: [''],
    nombre_organizacion: [''],
    descripcion: [''],
  });
  userFilters = this.fb.nonNullable.group({ q: [''], rol: [''] });
  activityFilters = this.fb.nonNullable.group({ estado: [''] });
  ngOnInit() {
    void this.api.perform(() => this.load());
  }
  async load() {
    this.skills.set(await this.api.get('/habilidades'));
    this.stats.set(await this.api.get('/admin/estadisticas'));
    await this.loadUsers();
    this.organizations.set(await this.api.get('/admin/organizaciones'));
    await this.loadActivities();
  }
  async loadUsers() {
    const f = this.userFilters.getRawValue();
    const p = new URLSearchParams({ q: f.q });
    if (f.rol) p.set('rol', f.rol);
    this.users.set(await this.api.get('/admin/usuarios?' + p));
  }
  async loadActivities() {
    const f = this.activityFilters.getRawValue();
    this.activities.set(
      await this.api.get('/admin/actividades' + (f.estado ? '?estado=' + f.estado : '')),
    );
  }
  filterUsers() {
    void this.api.perform(() => this.loadUsers());
  }
  filterActivities() {
    void this.api.perform(() => this.loadActivities());
  }
  create() {
    this.form.markAllAsTouched();
    if (this.form.invalid) return;
    const v = this.form.getRawValue();
    if (v.password !== v.password_confirmation) {
      this.api.failed.set(true);
      this.api.message.set('Las contraseñas no coinciden.');
      return;
    }
    if (this.tab === 'Usuarios' && !/^[0-9]{8}$/.test(v.dni)) {
      this.api.failed.set(true);
      this.api.message.set('El DNI debe contener exactamente ocho dígitos.');
      return;
    }
    if (this.tab === 'Organizaciones' && (!v.nombre_organizacion.trim() || !v.descripcion.trim())) {
      this.api.failed.set(true);
      this.api.message.set('Complete el nombre y descripción de organización.');
      return;
    }
    const common = {
      username: v.username,
      password: v.password,
      nombre: v.nombre,
      apellidos: v.apellidos,
    };
    const body =
      this.tab === 'Usuarios'
        ? {
            ...common,
            password_confirmation: v.password_confirmation,
            dni: v.dni,
            descripcion: v.descripcion_personal,
            habilidades: this.selectedSkills(),
          }
        : { ...common, nombre_organizacion: v.nombre_organizacion, descripcion: v.descripcion };
    void this.api.perform(async () => {
      await this.api.change(
        'POST',
        this.tab === 'Usuarios' ? '/admin/usuarios' : '/admin/organizaciones',
        body,
      );
      this.form.reset();
      this.selectedSkills.set([]);
      this.creating = false;
      await this.load();
    }, 'Cuenta creada.');
  }
  active(u: User) {
    void this.api.perform(async () => {
      await this.api.change('PATCH', `/admin/usuarios/${u.id_usuario}/estado`, {
        activo: !u.activo,
      });
      await this.load();
    }, 'Estado actualizado.');
  }
  toggleSkill(id: number) {
    this.selectedSkills.update((values) =>
      values.includes(id)
        ? values.filter((v) => v !== id)
        : values.length < 5
          ? [...values, id]
          : values,
    );
  }
  orgState(o: Organization, estado: string) {
    void this.api.perform(async () => {
      await this.api.change('PATCH', `/admin/organizaciones/${o.id_organizacion}/estado`, {
        estado,
      });
      await this.load();
    }, 'Organización actualizada.');
  }
  canCancel(a: Activity) {
    return a.estado === 'publicada' && new Date(a.fecha_inicio) > new Date();
  }
  cancel(a: Activity) {
    if (!confirm('¿Cancelar esta actividad y sus inscripciones?')) return;
    void this.api.perform(async () => {
      await this.api.change('POST', `/admin/actividades/${a.id_actividad}/cancelar`);
      await this.load();
    }, 'Actividad cancelada.');
  }
}
