import {
  Component,
  Input,
  Output,
  EventEmitter,
  OnChanges,
  SimpleChanges,
  OnDestroy,
  inject,
  signal,
} from '@angular/core';
import { Api } from './api.service';
import { Applicant, Certificate } from './models';
import { State, CertificateView } from './shared';

@Component({
  selector: 'app-applicant-card',
  standalone: true,
  imports: [State, CertificateView],
  template: ` <section class="panel my-4 applicant-panel" aria-label="Perfil del postulante">
    <div class="d-flex justify-content-between gap-3">
      <h2>Perfil del postulante</h2>
      <button class="btn btn-outline-secondary" (click)="close()">Cerrar ficha</button>
    </div>
    @if (data(); as p) {
      <h3 class="mt-3">{{ p.nombre }} {{ p.apellidos }}</h3>
      <p>{{ p.username }} · <app-state [value]="p.estado_inscripcion" /></p>
      <p class="preserve">{{ p.descripcion || 'Sin descripción personal.' }}</p>
      <p>
        Habilidades declaradas:
        @for (s of p.habilidades; track s.id_habilidad) {
          <span class="badge me-1 mb-1">{{ s.nombre }}</span>
        } @empty {
          Sin habilidades declaradas.
        }
      </p>
      <p class="small text-secondary">Las habilidades no constituyen acreditaciones verificadas.</p>
      <div class="d-flex gap-3 flex-wrap align-items-center my-3">
        <span
          >DNI: <strong>{{ dni() || p.dni_enmascarado || 'Pendiente' }}</strong></span
        >
        @if (!dni() && p.dni_enmascarado) {
          <button
            class="btn btn-outline-secondary btn-sm"
            [disabled]="api.busy()"
            (click)="reveal()"
          >
            Consultar DNI completo
          </button>
        }
        @if (dni()) {
          <button class="btn btn-outline-secondary btn-sm" (click)="hide()">Ocultar DNI</button>
        }
      </div>
      <div class="row g-3 my-3">
        <div class="col-sm-4">
          <div class="stat">
            <strong>{{ p.participaciones }}</strong
            ><span>Participaciones efectivas</span>
          </div>
        </div>
        <div class="col-sm-4">
          <div class="stat">
            <strong>{{ p.certificados }}</strong
            ><span>Certificados</span>
          </div>
        </div>
        <div class="col-sm-4">
          <div class="stat">
            <strong>{{ p.inasistencias }}</strong
            ><span>Inasistencias registradas</span>
          </div>
        </div>
      </div>
      @if (canDecide) {
        <div class="d-flex gap-2 my-3">
          <button
            class="btn btn-primary"
            [disabled]="api.busy() || !hasSeat"
            (click)="decide('aceptar')"
          >
            Aceptar inscripción</button
          ><button
            class="btn btn-outline-danger"
            [disabled]="api.busy()"
            (click)="decide('rechazar')"
          >
            Rechazar inscripción
          </button>
        </div>
      }
      <h3 class="h4 mt-4">Certificados obtenidos</h3>
      @for (c of p.certificados_obtenidos; track c.id_certificado) {
        <div class="border-bottom py-3">
          <h4 class="h5">{{ c.titulo }}</h4>
          <p>{{ c.organizacion }}</p>
          <p class="code">{{ c.codigo_verificacion }}</p>
          <button
            class="btn btn-outline-primary btn-sm"
            [disabled]="api.busy()"
            (click)="view(c.id_certificado)"
          >
            Visualizar certificado
          </button>
        </div>
      } @empty {
        <p>No hay certificados registrados.</p>
      }
      @if (certificate(); as c) {
        <app-certificate [data]="c" />
      }
      <p class="small text-secondary mt-4">
        Acceso limitado a este proceso de participación. No copies ni difundas los datos personales.
      </p>
    }
  </section>`,
})
export class ApplicantCard implements OnChanges, OnDestroy {
  api = inject(Api);
  @Input({ required: true }) enrollmentId!: number;
  @Input() canDecide = false;
  @Input() hasSeat = false;
  @Output() dismissed = new EventEmitter<void>();
  @Output() decision = new EventEmitter<string>();
  data = signal<Applicant | null>(null);
  dni = signal<string | null>(null);
  certificate = signal<Certificate | null>(null);
  private timer: ReturnType<typeof setTimeout> | undefined;
  private revision = 0;
  path() {
    return `/organizacion/inscripciones/${this.enrollmentId}/postulante`;
  }
  ngOnChanges(changes: SimpleChanges) {
    if (!changes['enrollmentId']) return;
    this.ngOnDestroy();
    const id = this.enrollmentId,
      revision = this.revision;
    void this.api.perform(async () => {
      const data = await this.api.get<Applicant>(this.path());
      if (this.enrollmentId === id && this.revision === revision) this.data.set(data);
    });
  }
  reveal() {
    const revision = this.revision;
    void this.api.perform(async () => {
      const result = await this.api.get<{ dni: string }>(this.path() + '/dni');
      if (this.revision !== revision) return;
      this.dni.set(result.dni);
      this.timer = setTimeout(() => this.hide(), 30000);
    });
  }
  hide() {
    this.dni.set(null);
    clearTimeout(this.timer);
  }
  view(id: number) {
    const revision = this.revision;
    this.certificate.set(null);
    void this.api.perform(async () => {
      const certificate = await this.api.get<Certificate>(this.path() + '/certificados/' + id);
      if (this.revision === revision) this.certificate.set(certificate);
    });
  }
  decide(action: string) {
    this.hide();
    this.decision.emit(action);
  }
  close() {
    this.ngOnDestroy();
    this.dismissed.emit();
  }
  ngOnDestroy() {
    this.revision++;
    this.hide();
    this.data.set(null);
    this.certificate.set(null);
  }
}
