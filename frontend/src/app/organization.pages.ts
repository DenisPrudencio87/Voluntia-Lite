import { Component, OnInit, Input, Output, EventEmitter, inject, signal } from '@angular/core';
import { CommonModule } from '@angular/common';
import { FormBuilder, ReactiveFormsModule, Validators, AbstractControl } from '@angular/forms';
import { ActivatedRoute, RouterLink } from '@angular/router';
import { Api } from './api.service';
import { Activity, Category, Certificate, Enrollment } from './models';
import { State, CertificateView } from './shared';
import { dateOrder, allowedImage } from './form-validators';
import { ActivityImage } from './activity-image';
import { ApplicantCard } from './applicant-card';

@Component({
  selector: 'app-activity-form',
  standalone: true,
  imports: [ReactiveFormsModule, ActivityImage],
  template: ` <form [formGroup]="form" (ngSubmit)="submit()" class="row g-3">
    <div class="col-md-8">
      <label for="title" class="form-label">Título</label
      ><input id="title" class="form-control" formControlName="titulo" maxlength="150" />
    </div>
    <div class="col-md-4">
      <label for="cat" class="form-label">Categoría</label
      ><select id="cat" class="form-select" formControlName="id_categoria">
        @for (c of categories; track c.id_categoria) {
          <option [ngValue]="c.id_categoria">{{ c.nombre }}</option>
        }
      </select>
    </div>
    <div class="col-12">
      <label for="description" class="form-label">Descripción</label
      ><textarea
        id="description"
        class="form-control"
        formControlName="descripcion"
        rows="3"
        maxlength="5000"
      ></textarea>
    </div>
    <div class="col-md-8">
      <label for="place" class="form-label">Lugar en Huancayo</label
      ><input id="place" class="form-control" formControlName="lugar" maxlength="250" />
    </div>
    <div class="col-md-4">
      <label for="capacity" class="form-label">Cupo máximo</label
      ><input
        id="capacity"
        type="number"
        class="form-control"
        formControlName="cupo_maximo"
        min="1"
        max="10000"
      />
    </div>
    <div class="col-md-6">
      <label for="start" class="form-label">Inicio (hora del dispositivo)</label
      ><input
        id="start"
        type="datetime-local"
        class="form-control"
        formControlName="fecha_inicio"
      />
    </div>
    <div class="col-md-6">
      <label for="end" class="form-label">Fin (hora del dispositivo)</label
      ><input
        id="end"
        type="datetime-local"
        class="form-control"
        formControlName="fecha_fin"
        [min]="form.controls.fecha_inicio.value"
        aria-describedby="date-error"
      />
    </div>
    @if (form.hasError('dateOrder')) {
      <p id="date-error" class="text-danger" role="alert">
        La fecha y hora de fin deben ser posteriores al inicio.
      </p>
    }
    <div class="col-12">
      <label for="image-url" class="form-label">URL HTTPS de imagen (opcional)</label
      ><input
        id="image-url"
        type="url"
        class="form-control"
        formControlName="imagen_url"
        maxlength="2048"
        placeholder="https://…"
      /><small
        >Proveedores autorizados: {{ api.config().imagen_hosts.join(', ') }}. Utiliza imágenes con
        permiso de uso; no incluyas datos personales.</small
      >
      @if (form.controls.imagen_url.hasError('imageHost')) {
        <p class="text-danger" role="alert">
          Utiliza HTTPS, un host autorizado y una URL sin credenciales.
        </p>
      }
      @if (form.controls.imagen_url.value && !form.controls.imagen_url.invalid) {
        <div class="image-preview mt-3">
          <app-activity-image
            [url]="form.controls.imagen_url.value"
            [category]="form.controls.id_categoria.value"
            alt="Vista previa de la actividad"
          />
        </div>
      }
    </div>
    <div class="col-12">
      <label class="form-check"
        ><input type="checkbox" class="form-check-input" formControlName="aire_libre" /> Actividad
        al aire libre</label
      >
    </div>
    @if (form.invalid && form.touched) {
      <p class="text-danger">Completa todos los campos y utiliza un cupo positivo.</p>
    }
    <div class="col-12">
      <button class="btn btn-primary" [disabled]="api.busy() || form.invalid">
        Guardar borrador
      </button>
    </div>
  </form>`,
})
export class ActivityForm implements OnInit {
  api = inject(Api);
  fb = inject(FormBuilder);
  @Input() initial: Activity | null = null;
  @Input() categories: Category[] = [];
  @Output() saved = new EventEmitter<unknown>();
  form = this.fb.nonNullable.group(
    {
      titulo: ['', Validators.required],
      descripcion: ['', Validators.required],
      id_categoria: [1, Validators.required],
      lugar: ['', Validators.required],
      cupo_maximo: [10, [Validators.required, Validators.min(1), Validators.max(10000)]],
      fecha_inicio: ['', Validators.required],
      fecha_fin: ['', Validators.required],
      aire_libre: [false],
      imagen_url: [
        '',
        [
          (control: AbstractControl) =>
            allowedImage(control.value, this.api.config().imagen_hosts)
              ? null
              : { imageHost: true },
        ],
      ],
    },
    { validators: dateOrder },
  );
  ngOnInit() {
    if (this.initial) {
      const a = this.initial;
      this.form.patchValue({
        ...a,
        fecha_inicio: this.local(a.fecha_inicio),
        fecha_fin: this.local(a.fecha_fin),
        imagen_url: a.imagen_url ?? '',
      });
    }
  }
  local(date: string) {
    const d = new Date(date);
    return new Date(d.getTime() - d.getTimezoneOffset() * 60000).toISOString().slice(0, 16);
  }
  submit() {
    this.form.markAllAsTouched();
    if (this.form.invalid) return;
    const v = this.form.getRawValue();
    this.saved.emit({
      ...v,
      imagen_url: v.imagen_url || null,
      fecha_inicio: new Date(v.fecha_inicio).toISOString(),
      fecha_fin: new Date(v.fecha_fin).toISOString(),
    });
  }
}

@Component({
  standalone: true,
  imports: [CommonModule, RouterLink, State, ActivityForm],
  template: ` <p class="eyebrow">PANEL ORGANIZACIÓN</p>
    <h1>{{ summary()['nombre'] }}</h1>
    <p>Estado de organización: <app-state [value]="state()" /></p>
    @if (state() !== 'aprobada') {
      <div class="alert alert-warning">
        Tu organización debe estar aprobada para gestionar actividades y participantes. Puedes
        consultar tus registros.
      </div>
    }
    <div class="row g-3 my-4">
      @for (key of metrics; track key) {
        <div class="col-6 col-lg">
          <div class="stat">
            <strong>{{ summary()[key] ?? 0 }}</strong
            ><span>{{ key }}</span>
          </div>
        </div>
      }
    </div>
    <div class="d-flex justify-content-between flex-wrap gap-3 mb-3">
      <h2>Mis actividades</h2>
      @if (state() === 'aprobada') {
        <button class="btn btn-primary" (click)="creating = !creating">
          {{ creating ? 'Cerrar formulario' : 'Nueva actividad' }}
        </button>
      }
    </div>
    @if (creating) {
      <section class="panel mb-4">
        <h2 class="h4">Nueva actividad</h2>
        <app-activity-form [categories]="categories()" (saved)="create($event)" />
      </section>
    }
    <section class="panel">
      <div class="table-responsive">
        <table class="table align-middle">
          <thead>
            <tr>
              <th>Actividad</th>
              <th>Inicio</th>
              <th>Estado</th>
              <th>Cupos</th>
              <th>Gestión</th>
            </tr>
          </thead>
          <tbody>
            @for (a of activities(); track a.id_actividad) {
              <tr>
                <td>
                  <strong>{{ a.titulo }}</strong>
                  <div class="text-secondary">{{ a.categoria }}</div>
                </td>
                <td>{{ a.fecha_inicio | date: 'dd/MM/yyyy HH:mm' : '-0500' }}</td>
                <td><app-state [value]="a.estado" /></td>
                <td>{{ a.cupos_disponibles }} / {{ a.cupo_maximo }}</td>
                <td>
                  <a
                    class="btn btn-outline-primary btn-sm"
                    [routerLink]="['/panel/organizacion/actividad', a.id_actividad]"
                    >Gestionar</a
                  >
                </td>
              </tr>
            } @empty {
              <tr>
                <td colspan="5">Aún no has creado actividades.</td>
              </tr>
            }
          </tbody>
        </table>
      </div>
    </section>`,
})
export class OrganizationPage implements OnInit {
  api = inject(Api);
  activities = signal<Activity[]>([]);
  summary = signal<Partial<Record<string, string | number>>>({});
  categories = signal<Category[]>([]);
  creating = false;
  metrics = ['actividades', 'finalizadas', 'aceptadas', 'asistencias', 'certificados'];
  state() {
    return String(this.summary()['estado'] ?? '');
  }
  ngOnInit() {
    void this.api.perform(() => this.load());
  }
  async load() {
    this.summary.set(await this.api.get('/organizacion/resumen'));
    this.activities.set(await this.api.get('/organizacion/actividades'));
    this.categories.set(await this.api.get('/categorias'));
  }
  create(data: unknown) {
    void this.api.perform(async () => {
      await this.api.change('POST', '/organizacion/actividades', data);
      this.creating = false;
      await this.load();
    }, 'Borrador creado.');
  }
}

@Component({
  standalone: true,
  imports: [CommonModule, RouterLink, State, ActivityForm, CertificateView, ApplicantCard],
  template: ` <a routerLink="/panel/organizacion">Volver a mis actividades</a>
    @if (activity(); as a) {
      <header class="my-4">
        <p class="eyebrow">GESTIÓN DE ACTIVIDAD</p>
        <h1>{{ a.titulo }}</h1>
        <app-state [value]="a.estado" />
      </header>
      <nav class="nav nav-pills gap-2 mb-4" aria-label="Gestión centralizada">
        @for (t of tabs; track t) {
          <button class="nav-link" [class.active]="tab === t" (click)="tab = t">{{ t }}</button>
        }
      </nav>
      @if (!enabled()) {
        <p class="alert alert-warning">Organización no aprobada. Gestión deshabilitada.</p>
      }
      @if (tab === 'Información') {
        <section class="panel">
          @if (a.estado === 'borrador' && enabled()) {
            <app-activity-form [initial]="a" [categories]="categories()" (saved)="save($event)" />
          } @else {
            <p class="preserve">{{ a.descripcion }}</p>
            <p>{{ a.lugar }}</p>
            <p>
              Inicio: {{ a.fecha_inicio | date: 'dd/MM/yyyy HH:mm' : '-0500' }} · Fin:
              {{ a.fecha_fin | date: 'dd/MM/yyyy HH:mm' : '-0500' }}
            </p>
            <p>
              {{ a.cupos_disponibles }} / {{ a.cupo_maximo }} cupos disponibles ·
              {{ a.aire_libre ? 'Al aire libre' : 'Interior' }}
            </p>
          }
          <div class="d-flex flex-wrap gap-2 mt-4">
            @if (enabled()) {
              @if (a.estado === 'borrador' && future()) {
                <button
                  class="btn btn-primary"
                  [disabled]="api.busy()"
                  (click)="action('publicar')"
                >
                  Publicar
                </button>
              }
              @if (['borrador', 'publicada'].includes(a.estado) && future()) {
                <button
                  class="btn btn-outline-danger"
                  [disabled]="api.busy()"
                  (click)="action('cancelar')"
                >
                  Cancelar actividad
                </button>
              }
              @if (a.estado === 'publicada' && ended()) {
                <button
                  class="btn btn-primary"
                  [disabled]="api.busy()"
                  (click)="action('finalizar')"
                >
                  Finalizar actividad
                </button>
              }
            }
          </div>
        </section>
      }
      @if (tab === 'Inscripciones') {
        <section class="panel">
          <h2>Solicitudes de participación</h2>
          <div class="table-responsive">
            <table class="table align-middle">
              <thead>
                <tr>
                  <th>Voluntario</th>
                  <th>Estado</th>
                  <th>Acciones</th>
                </tr>
              </thead>
              <tbody>
                @for (i of participants(); track i.id_inscripcion) {
                  <tr>
                    <td>
                      {{ i.nombre }} {{ i.apellidos }}
                      @if (!i.activo) {
                        <span class="text-danger">(suspendido)</span>
                      }
                    </td>
                    <td><app-state [value]="i.estado" /></td>
                    <td>
                      @if (
                        enabled() &&
                        a.estado === 'publicada' &&
                        !ended() &&
                        ['pendiente', 'aceptada'].includes(i.estado)
                      ) {
                        <button
                          class="btn btn-sm btn-outline-primary mb-2"
                          [disabled]="api.busy()"
                          (click)="openApplicant(i)"
                        >
                          Ver postulante
                        </button>
                      }
                      @if (
                        enabled() &&
                        i.estado === 'pendiente' &&
                        a.estado === 'publicada' &&
                        future()
                      ) {
                        <div class="d-flex flex-wrap gap-2">
                          <button
                            class="btn btn-sm btn-primary"
                            [disabled]="api.busy() || !i.activo || a.cupos_disponibles < 1"
                            (click)="participantAction(i, 'aceptar')"
                          >
                            Aceptar</button
                          ><button
                            class="btn btn-sm btn-outline-danger"
                            [disabled]="api.busy()"
                            (click)="participantAction(i, 'rechazar')"
                          >
                            Rechazar
                          </button>
                        </div>
                      }
                    </td>
                  </tr>
                } @empty {
                  <tr>
                    <td colspan="3">No hay inscripciones.</td>
                  </tr>
                }
              </tbody>
            </table>
          </div>
        </section>
        @if (applicantRow(); as i) {
          <app-applicant-card
            [enrollmentId]="i.id_inscripcion"
            [canDecide]="enabled() && future() && i.estado === 'pendiente'"
            [hasSeat]="a.cupos_disponibles > 0 && i.activo"
            (dismissed)="applicantRow.set(null)"
            (decision)="participantAction(i, $event)"
          />
        }
      }
      @if (tab === 'Asistencia') {
        <section class="panel">
          <h2>Registro de asistencia</h2>
          <p>Disponible después de la fecha de fin; se bloquea al finalizar la actividad.</p>
          <div class="table-responsive">
            <table class="table align-middle">
              <thead>
                <tr>
                  <th>Voluntario</th>
                  <th>Registro</th>
                  <th>Acciones</th>
                </tr>
              </thead>
              <tbody>
                @for (i of accepted(); track i.id_inscripcion) {
                  <tr>
                    <td>{{ i.nombre }} {{ i.apellidos }}</td>
                    <td>
                      {{
                        i.asistio === null ? 'Sin registrar' : i.asistio ? 'Asistió' : 'No asistió'
                      }}
                    </td>
                    <td>
                      @if (enabled() && ended() && a.estado === 'publicada') {
                        <div class="d-flex flex-wrap gap-2">
                          <button
                            class="btn btn-primary btn-sm"
                            [disabled]="api.busy()"
                            (click)="attendance(i, true)"
                          >
                            Asistió</button
                          ><button
                            class="btn btn-outline-secondary btn-sm"
                            [disabled]="api.busy()"
                            (click)="attendance(i, false)"
                          >
                            No asistió
                          </button>
                        </div>
                      }
                    </td>
                  </tr>
                } @empty {
                  <tr>
                    <td colspan="3">No hay participantes aceptados.</td>
                  </tr>
                }
              </tbody>
            </table>
          </div>
        </section>
      }
      @if (tab === 'Certificados') {
        <section class="panel">
          <h2>Reconocer la participación</h2>
          <p>Se emite tras finalizar la actividad y acreditar la asistencia afirmativa.</p>
          @for (i of eligible(); track i.id_inscripcion) {
            <div class="border-bottom py-3">
              <h3 class="h5">{{ i.nombre }} {{ i.apellidos }}</h3>
              @if (i.codigo_verificacion) {
                <button class="btn btn-outline-primary" (click)="view(i)">Ver certificado</button>
                <p class="code mt-2">{{ i.codigo_verificacion }}</p>
              } @else if (a.estado === 'finalizada' && enabled()) {
                <button
                  class="btn btn-primary"
                  [disabled]="api.busy()"
                  (click)="participantAction(i, 'certificado')"
                >
                  Emitir certificado
                </button>
              }
            </div>
          } @empty {
            <p>No hay participantes con asistencia afirmativa.</p>
          }
        </section>
        @if (selected(); as c) {
          <app-certificate [data]="c" />
        }
      }
    }`,
})
export class ManagePage implements OnInit {
  api = inject(Api);
  route = inject(ActivatedRoute);
  id = Number(this.route.snapshot.paramMap.get('id'));
  activity = signal<Activity | null>(null);
  participants = signal<Enrollment[]>([]);
  categories = signal<Category[]>([]);
  enabled = signal(false);
  selected = signal<Certificate | null>(null);
  applicantRow = signal<Enrollment | null>(null);
  tabs = ['Información', 'Inscripciones', 'Asistencia', 'Certificados'];
  tab = this.tabs[0];
  ngOnInit() {
    void this.api.perform(() => this.load());
  }
  async load() {
    this.applicantRow.set(null);
    this.activity.set(await this.api.get('/organizacion/actividades/' + this.id));
    this.participants.set(
      await this.api.get('/organizacion/actividades/' + this.id + '/inscripciones'),
    );
    this.categories.set(await this.api.get('/categorias'));
    const org = await this.api.get<{ estado: string }>('/organizacion/resumen');
    this.enabled.set(org.estado === 'aprobada');
  }
  future() {
    return new Date(this.activity()!.fecha_inicio) > new Date();
  }
  ended() {
    return new Date(this.activity()!.fecha_fin) <= new Date();
  }
  accepted() {
    return this.participants().filter((i) => i.estado === 'aceptada');
  }
  eligible() {
    return this.accepted().filter((i) => i.asistio);
  }
  save(data: unknown) {
    void this.api.perform(async () => {
      await this.api.change('PUT', '/organizacion/actividades/' + this.id, data);
      await this.load();
    }, 'Borrador actualizado.');
  }
  action(action: string) {
    if (action === 'cancelar' && !confirm('¿Cancelar actividad y sus inscripciones?')) return;
    void this.api.perform(async () => {
      await this.api.change('POST', `/organizacion/actividades/${this.id}/${action}`);
      await this.load();
    }, 'Actividad actualizada.');
  }
  participantAction(i: Enrollment, action: string) {
    this.applicantRow.set(null);
    void this.api.perform(async () => {
      await this.api.change('POST', `/organizacion/inscripciones/${i.id_inscripcion}/${action}`);
      await this.load();
    }, 'Registro actualizado.');
  }
  attendance(i: Enrollment, asistio: boolean) {
    void this.api.perform(async () => {
      await this.api.change('PUT', `/organizacion/inscripciones/${i.id_inscripcion}/asistencia`, {
        asistio,
      });
      await this.load();
    }, 'Asistencia guardada.');
  }
  view(i: Enrollment) {
    const a = this.activity()!;
    this.selected.set({
      id_certificado: i.id_certificado!,
      codigo_verificacion: i.codigo_verificacion!,
      nombre: i.nombre,
      apellidos: i.apellidos,
      titulo: a.titulo,
      organizacion: a.organizacion,
      fecha_inicio: a.fecha_inicio,
      fecha_emision: i.fecha_emision!,
    });
  }
  openApplicant(i: Enrollment) {
    this.applicantRow.set(i);
  }
}
