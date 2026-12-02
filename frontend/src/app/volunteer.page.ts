import { Component, OnInit, inject, signal } from '@angular/core';
import { CommonModule } from '@angular/common';
import { RouterLink } from '@angular/router';
import { FormBuilder, ReactiveFormsModule, Validators } from '@angular/forms';
import { Api } from './api.service';
import { Certificate, Enrollment, User } from './models';
import { State, CertificateView } from './shared';
@Component({
  standalone: true,
  imports: [CommonModule, RouterLink, ReactiveFormsModule, State, CertificateView],
  template: ` <p class="eyebrow">PANEL VOLUNTARIO</p>
    <div class="d-flex justify-content-between flex-wrap gap-3">
      <h1>Hola, {{ api.user()?.nombre }}.</h1>
      <a routerLink="/actividades" class="btn btn-primary align-self-start">Explorar actividades</a>
    </div>
    <p class="text-secondary">Aquí puedes seguir cada paso de tu participación.</p>
    <div class="row g-3 my-3">
      @for (s of summary(); track s.label) {
        <div class="col-6 col-lg-3">
          <div class="stat">
            <strong>{{ s.value }}</strong
            ><span>{{ s.label }}</span>
          </div>
        </div>
      }
    </div>
    <nav class="nav nav-pills gap-2 my-4" aria-label="Secciones voluntario">
      @for (t of tabs; track t) {
        <button class="nav-link" [class.active]="tab === t" (click)="tab = t">{{ t }}</button>
      }
    </nav>
    @if (tab === 'Mis actividades') {
      <section class="panel">
        <h2>Mis actividades</h2>
        <div class="table-responsive">
          <table class="table align-middle">
            <thead>
              <tr>
                <th>Actividad</th>
                <th>Organización</th>
                <th>Fecha</th>
                <th>Estado</th>
                <th>Acciones</th>
              </tr>
            </thead>
            <tbody>
              @for (i of enrollments(); track i.id_inscripcion) {
                <tr>
                  <td>{{ i.titulo }}</td>
                  <td>{{ i.organizacion }}</td>
                  <td>{{ i.fecha_inicio | date: 'dd/MM/yyyy HH:mm' : '-0500' }}</td>
                  <td>
                    <app-state [value]="i.estado" />
                    @if (i.asistio) {
                      <span class="badge text-bg-success ms-1">Asistió</span>
                    }
                  </td>
                  <td>
                    @if (canCancel(i)) {
                      <button
                        class="btn btn-sm btn-outline-danger"
                        [disabled]="api.busy()"
                        (click)="cancel(i.id_inscripcion)"
                      >
                        Cancelar inscripción
                      </button>
                    }
                  </td>
                </tr>
              } @empty {
                <tr>
                  <td colspan="5">Aún no tienes inscripciones.</td>
                </tr>
              }
            </tbody>
          </table>
        </div>
      </section>
    }
    @if (tab === 'Mis certificados') {
      <h2>Mis certificados</h2>
      @for (c of certificates(); track c.id_certificado) {
        <app-certificate [data]="c" />
      } @empty {
        <p class="empty">
          Los certificados aparecerán tras registrar tu asistencia y finalizar la actividad.
        </p>
      }
    }
    @if (tab === 'Mi perfil') {
      <section class="panel login-panel">
        <h2>Mi perfil</h2>
        <p>
          Usuario: <strong>{{ api.user()?.username }}</strong>
        </p>
        <form [formGroup]="form" (ngSubmit)="save()">
          <label for="name" class="form-label">Nombre</label
          ><input
            id="name"
            class="form-control mb-3"
            formControlName="nombre"
            maxlength="100"
          /><label for="surname" class="form-label">Apellidos</label
          ><input
            id="surname"
            class="form-control"
            formControlName="apellidos"
            maxlength="100"
          /><button class="btn btn-primary mt-3" [disabled]="api.busy() || form.invalid">
            Guardar
          </button>
        </form>
      </section>
    }`,
})
export class VolunteerPage implements OnInit {
  api = inject(Api);
  fb = inject(FormBuilder);
  enrollments = signal<Enrollment[]>([]);
  certificates = signal<Certificate[]>([]);
  tabs = ['Mis actividades', 'Mis certificados', 'Mi perfil'];
  tab = this.tabs[0];
  form = this.fb.nonNullable.group({
    nombre: [this.api.user()?.nombre ?? '', Validators.required],
    apellidos: [this.api.user()?.apellidos ?? '', Validators.required],
  });
  ngOnInit() {
    void this.api.perform(() => this.load());
  }
  async load() {
    this.enrollments.set(await this.api.get<Enrollment[]>('/voluntario/inscripciones'));
    this.certificates.set(await this.api.get<Certificate[]>('/voluntario/certificados'));
  }
  summary() {
    return [
      {
        label: 'Pendientes',
        value: this.enrollments().filter((i) => i.estado === 'pendiente').length,
      },
      {
        label: 'Aceptadas',
        value: this.enrollments().filter((i) => i.estado === 'aceptada').length,
      },
      { label: 'Participaciones', value: this.enrollments().filter((i) => i.asistio).length },
      { label: 'Certificados', value: this.certificates().length },
    ];
  }
  canCancel(i: Enrollment) {
    return (
      ['pendiente', 'aceptada'].includes(i.estado) &&
      i.estado_actividad === 'publicada' &&
      new Date(i.fecha_inicio) > new Date()
    );
  }
  cancel(id: number) {
    if (
      !confirm('¿Cancelar esta inscripción? No podrás volver a inscribirte a la misma actividad.')
    )
      return;
    void this.api.perform(async () => {
      await this.api.change('POST', `/voluntario/inscripciones/${id}/cancelar`);
      await this.load();
    }, 'Inscripción cancelada.');
  }
  save() {
    void this.api.perform(
      async () =>
        this.api.user.set(
          await this.api.change<User>('PUT', '/voluntario/perfil', this.form.getRawValue()),
        ),
      'Perfil actualizado.',
    );
  }
}
