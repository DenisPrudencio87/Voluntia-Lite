import { Component, OnInit, inject, signal } from '@angular/core';
import { CommonModule } from '@angular/common';
import { FormBuilder, ReactiveFormsModule, Validators } from '@angular/forms';
import { ActivatedRoute, Router, RouterLink } from '@angular/router';
import { Api } from './api.service';
import { Activity, Category, User, Weather } from './models';
import { State } from './shared';
import { ActivityImage } from './activity-image';

@Component({
  standalone: true,
  imports: [CommonModule, RouterLink, ReactiveFormsModule, ActivityImage],
  template: ` @if (home) {
      <section class="hero rounded-4 p-4 p-md-5 mb-5">
        <div class="row align-items-center g-4">
          <div class="col-lg-8">
            <p class="eyebrow">VOLUNTARIADO EN HUANCAYO</p>
            <h1>Cada acción<br /><em>cuenta.</em></h1>
            <p class="lead mt-3">
              Conecta con tu comunidad. Encuentra una causa y comparte tu tiempo para construir un
              lugar mejor.
            </p>
            <a routerLink="/actividades" class="btn btn-light btn-lg mt-2">Explorar actividades</a>
          </div>
          <div class="col-lg-4">
            <div class="hero-note">
              <app-activity-image
                [category]="1"
                alt="Ilustración de un paisaje natural y árboles"
                [eager]="true"
              />
              <h2>Pequeñas acciones.<br />Impacto compartido.</h2>
              <p>Medio ambiente · Educación · Solidaridad</p>
            </div>
          </div>
        </div>
      </section>
      <div class="row g-3 mb-5">
        @for (stat of stats() | keyvalue; track stat.key) {
          <div class="col-6 col-lg-3">
            <div class="stat">
              <strong>{{ stat.value }}</strong
              ><span>{{ stat.key.replaceAll('_', ' ') }}</span>
            </div>
          </div>
        }
      </div>
      <div class="mb-5">
        <h2>Participar es sencillo</h2>
        <p>
          Explora una actividad, solicita tu inscripción con tu cuenta y consulta la aceptación en
          tu panel. Participa y recibe tu certificado cuando se registre tu asistencia.
        </p>
      </div>
    }
    <div class="d-flex flex-wrap justify-content-between gap-2 mb-3">
      <div>
        <p class="eyebrow">ENCUENTRA TU PRÓXIMA CAUSA</p>
        <h2>{{ home ? 'Actividades para sumar' : 'Explorar actividades' }}</h2>
      </div>
      <span class="text-secondary align-self-end">{{ activities().length }} oportunidades</span>
    </div>
    <form [formGroup]="filters" (ngSubmit)="search()" class="row g-3 filter-bar mb-4">
      <div class="col-md-5">
        <label for="search" class="form-label">Buscar</label
        ><input
          id="search"
          class="form-control"
          formControlName="q"
          placeholder="¿Qué causa te interesa?"
        />
      </div>
      <div class="col-md-3">
        <label for="category" class="form-label">Categoría</label
        ><select id="category" class="form-select" formControlName="categoria">
          <option value="">Todas</option>
          @for (c of categories(); track c.id_categoria) {
            <option [value]="c.id_categoria">{{ c.nombre }}</option>
          }
        </select>
      </div>
      <div class="col-md-2 d-flex align-items-end">
        <label class="form-check mb-2"
          ><input type="checkbox" class="form-check-input" formControlName="disponibles" /> Con
          cupos</label
        >
      </div>
      <div class="col-md-2 d-flex align-items-end">
        <button class="btn btn-primary w-100" [disabled]="api.busy()">Buscar</button>
      </div>
    </form>
    <div class="row g-4">
      @for (a of activities(); track a.id_actividad) {
        <div class="col-md-6 col-lg-4">
          <article class="card activity-card h-100">
            <app-activity-image [url]="a.imagen_url" [category]="a.id_categoria" [alt]="a.titulo" />
            <div class="card-body d-flex flex-column">
              <p class="text-secondary">{{ a.organizacion }}</p>
              <h3 class="h4">{{ a.titulo }}</h3>
              <p>{{ a.fecha_inicio | date: 'dd/MM/yyyy HH:mm' : '-0500' }} · Lima</p>
              <p>{{ a.lugar }}</p>
              <div class="d-flex justify-content-between align-items-center mt-auto gap-2">
                <strong class="text-success">{{ a.cupos_disponibles }} cupos</strong
                ><a class="btn btn-outline-primary" [routerLink]="['/actividades', a.id_actividad]"
                  >Ver actividad</a
                >
              </div>
            </div>
          </article>
        </div>
      } @empty {
        <p class="empty">No hay actividades que coincidan con tu búsqueda.</p>
      }
    </div>`,
})
export class PublicPage implements OnInit {
  api = inject(Api);
  router = inject(Router);
  fb = inject(FormBuilder);
  home = this.router.url === '/';
  activities = signal<Activity[]>([]);
  categories = signal<Category[]>([]);
  stats = signal<Record<string, number>>({});
  filters = this.fb.nonNullable.group({ q: [''], categoria: [''], disponibles: [false] });
  ngOnInit() {
    void this.api.perform(async () => {
      this.categories.set(await this.api.get<Category[]>('/categorias'));
      if (this.home) this.stats.set(await this.api.get<Record<string, number>>('/estadisticas'));
      await this.load();
    });
  }
  async load() {
    const f = this.filters.getRawValue();
    const p = new URLSearchParams({ q: f.q, disponibles: String(f.disponibles) });
    if (f.categoria) p.set('categoria', f.categoria);
    this.activities.set(await this.api.get<Activity[]>('/actividades?' + p));
  }
  search() {
    void this.api.perform(() => this.load());
  }
}

@Component({
  standalone: true,
  imports: [CommonModule, RouterLink, State, ActivityImage],
  template: ` <a routerLink="/actividades">Volver a actividades</a>
    @if (activity(); as a) {
      <section class="row g-4 mt-2">
        <div class="col-lg-8">
          <div class="detail-image rounded-4 mb-4">
            <app-activity-image
              [url]="a.imagen_url"
              [category]="a.id_categoria"
              [alt]="a.titulo"
              [eager]="true"
            />
          </div>
          <p class="eyebrow">{{ a.organizacion }}</p>
          <h1 class="page-title">{{ a.titulo }}</h1>
          <p class="lead preserve">{{ a.descripcion }}</p>
          <h2 class="h4 mt-4">El lugar</h2>
          <p>{{ a.lugar }} · Huancayo</p>
        </div>
        <aside class="col-lg-4">
          <div class="panel sticky-panel">
            <app-state [value]="a.estado" />
            <h2 class="h4 mt-4">Reserva tu participación</h2>
            <p>Inicio: {{ a.fecha_inicio | date: 'dd/MM/yyyy HH:mm' : '-0500' }}</p>
            <p>Fin: {{ a.fecha_fin | date: 'dd/MM/yyyy HH:mm' : '-0500' }}</p>
            <p>Hora de Lima (UTC−5)</p>
            <p>
              <strong>{{ a.cupos_disponibles }}</strong> de {{ a.cupo_maximo }} cupos disponibles
            </p>
            @if (!api.user()) {
              <a routerLink="/acceso" class="btn btn-primary w-100"
                >Inicia sesión para inscribirte</a
              >
            } @else if (api.user()?.rol === 'voluntario') {
              <button
                class="btn btn-primary w-100"
                (click)="enroll()"
                [disabled]="api.busy() || a.cupos_disponibles < 1"
              >
                Inscribirme
              </button>
            } @else {
              <p>La inscripción está disponible para voluntarios.</p>
            }
            @if (weather(); as w) {
              <div class="weather mt-4">
                <h3 class="h5">El tiempo en Huancayo</h3>
                @if (w.disponible) {
                  <p>
                    {{ w.temperature_2m_min }}–{{ w.temperature_2m_max }} °C · Lluvia
                    {{ w.precipitation_probability_max }}%
                  </p>
                  <p>{{ condition(w.weather_code) }} · {{ w.fecha }}</p>
                  <a href="https://open-meteo.com/" target="_blank" rel="noopener"
                    >Fuente: Open-Meteo</a
                  >
                }
                <p class="small mt-2">{{ w.mensaje }}</p>
              </div>
            }
          </div>
        </aside>
      </section>
    }`,
})
export class DetailPage implements OnInit {
  api = inject(Api);
  route = inject(ActivatedRoute);
  id = Number(this.route.snapshot.paramMap.get('id'));
  activity = signal<Activity | null>(null);
  weather = signal<Weather | null>(null);
  ngOnInit() {
    void this.api.perform(async () => {
      this.activity.set(await this.api.get<Activity>('/actividades/' + this.id));
      this.weather.set(await this.api.get<Weather>('/actividades/' + this.id + '/clima'));
    });
  }
  condition(code: number) {
    return code === 0
      ? 'Despejado'
      : code <= 3
        ? 'Parcialmente nublado o nublado'
        : code < 50
          ? 'Niebla'
          : code < 70
            ? 'Lluvia o llovizna'
            : code < 80
              ? 'Nieve'
              : code < 95
                ? 'Chubascos'
                : 'Tormenta';
  }
  enroll() {
    void this.api.perform(async () => {
      await this.api.change('POST', '/actividades/' + this.id + '/inscripciones');
    }, 'Solicitud enviada. Consulta su estado en Mi panel.');
  }
}

@Component({
  standalone: true,
  imports: [ReactiveFormsModule, RouterLink],
  template: ` <section class="login-panel panel mx-auto">
    <p class="eyebrow">BIENVENIDO A VOLUNTIA</p>
    <h1>Tu próxima acción<br />empieza aquí.</h1>
    <p class="text-secondary">Accede con tu nombre de usuario y contraseña.</p>
    <form [formGroup]="form" (ngSubmit)="submit()">
      <label for="username" class="form-label mt-3">Nombre de usuario</label
      ><input
        id="username"
        class="form-control"
        formControlName="username"
        autocomplete="username"
        maxlength="40"
      /><label for="password" class="form-label mt-3">Contraseña</label>
      <div class="input-group">
        <input
          id="password"
          class="form-control"
          [type]="visible ? 'text' : 'password'"
          formControlName="password"
          autocomplete="current-password"
        /><button
          type="button"
          class="btn btn-outline-secondary"
          (click)="visible = !visible"
          [attr.aria-pressed]="visible"
        >
          {{ visible ? 'Ocultar' : 'Mostrar' }}
        </button>
      </div>
      @if (form.invalid && form.touched) {
        <p class="text-danger mt-2">Escribe tu usuario y contraseña (mínimo 8 caracteres).</p>
      }
      <button class="btn btn-primary w-100 mt-4" [disabled]="api.busy()">
        {{ api.busy() ? 'Ingresando…' : 'Iniciar sesión' }}
      </button>
    </form>
    @if (api.config().registro_habilitado) {
      <p class="mt-4 mb-0">¿Aún no tienes una cuenta? <a routerLink="/registro">Crear cuenta</a></p>
    }
  </section>`,
})
export class LoginPage {
  api = inject(Api);
  router = inject(Router);
  fb = inject(FormBuilder);
  visible = false;
  form = this.fb.nonNullable.group({
    username: ['', [Validators.required, Validators.minLength(3)]],
    password: ['', [Validators.required, Validators.minLength(8)]],
  });
  submit() {
    this.form.markAllAsTouched();
    if (this.form.invalid) return;
    void this.api.perform(async () => {
      const user = await this.api.change<User>('POST', '/auth/login', this.form.getRawValue());
      this.api.user.set(user);
      await this.router.navigateByUrl(this.api.panel());
    });
  }
}

@Component({
  standalone: true,
  imports: [ReactiveFormsModule, CommonModule],
  template: ` <section class="panel mx-auto login-panel">
    <p class="eyebrow">RECONOCER LA PARTICIPACIÓN</p>
    <h1>Verifica un certificado</h1>
    <p>
      Introduce su código para consultar la validez. La verificación pública protege los datos
      personales del participante.
    </p>
    <form [formGroup]="form" (ngSubmit)="verify()">
      <label for="code" class="form-label">Código de verificación</label
      ><input id="code" class="form-control" formControlName="code" maxlength="64" /><button
        class="btn btn-primary mt-3"
        [disabled]="api.busy() || form.invalid"
      >
        Verificar
      </button>
    </form>
    @if (result(); as r) {
      <div class="alert alert-success mt-4">
        <h2 class="h4">Certificado válido</h2>
        <p>{{ r.titulo }} · {{ r.organizacion }}</p>
        <p>Emitido: {{ r.fecha_emision | date: 'dd/MM/yyyy' : '-0500' }}</p>
      </div>
    }
  </section>`,
})
export class VerifyPage {
  api = inject(Api);
  fb = inject(FormBuilder);
  form = this.fb.nonNullable.group({ code: ['', Validators.required] });
  result = signal<{ titulo: string; organizacion: string; fecha_emision: string } | null>(null);
  verify() {
    this.result.set(null);
    void this.api.perform(async () =>
      this.result.set(
        await this.api.get(
          '/certificados/verificar/' + encodeURIComponent(this.form.getRawValue().code),
        ),
      ),
    );
  }
}
