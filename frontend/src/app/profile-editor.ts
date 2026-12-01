import { Component, OnInit, inject, signal } from '@angular/core';
import { CommonModule } from '@angular/common';
import { FormBuilder, ReactiveFormsModule, Validators } from '@angular/forms';
import { RouterLink } from '@angular/router';
import { Api } from './api.service';
import { Skill, VolunteerProfile } from './models';

@Component({
  selector: 'app-profile-editor',
  standalone: true,
  imports: [CommonModule, ReactiveFormsModule, RouterLink],
  template: ` @if (profile(); as p) {
    <section class="panel registration-panel">
      <h2>Mi perfil</h2>
      <p>
        Username: <strong>{{ p.username }}</strong> · DNI:
        {{ p.dni_enmascarado ?? 'Pendiente de completar' }}
      </p>
      @if (!p.perfil_completo) {
        <div class="alert alert-info">
          <h3 class="h5">Completa tu perfil antes de postular</h3>
          <p>
            Tu cuenta conserva sus participaciones. Para nuevas inscripciones debes completar la
            identidad y aceptar el aviso.
          </p>
          <form [formGroup]="completion" (ngSubmit)="complete()">
            @if (!p.tiene_dni) {
              <label for="complete-dni" class="form-label">DNI ficticio (8 dígitos)</label
              ><input
                id="complete-dni"
                class="form-control mb-3"
                formControlName="dni"
                inputmode="numeric"
                maxlength="8"
                autocomplete="off"
              />
            }
            <label class="form-check"
              ><input
                type="checkbox"
                class="form-check-input"
                formControlName="acepta_privacidad"
              />
              He leído y acepto el
              <a routerLink="/privacidad" target="_blank" rel="noopener">aviso de privacidad</a
              >.</label
            ><button class="btn btn-primary mt-3" [disabled]="api.busy() || !canComplete()">
              Completar perfil
            </button>
          </form>
        </div>
      }
      <form [formGroup]="form" (ngSubmit)="save()" class="row g-3">
        <div class="col-md-6">
          <label for="name" class="form-label">Nombres</label
          ><input
            id="name"
            class="form-control"
            formControlName="nombre"
            maxlength="100"
            [readonly]="!p.puede_cambiar_nombre"
          />
        </div>
        <div class="col-md-6">
          <label for="surname" class="form-label">Apellidos</label
          ><input
            id="surname"
            class="form-control"
            formControlName="apellidos"
            maxlength="100"
            [readonly]="!p.puede_cambiar_nombre"
          />
        </div>
        <p class="text-secondary">
          {{
            p.puede_cambiar_nombre
              ? 'Puedes cambiar tus nombres. El siguiente cambio se habilitará 60 días después.'
              : 'Podrás cambiar tus nombres a partir del ' +
                (p.proximo_cambio_nombre | date: 'dd/MM/yyyy HH:mm' : '-0500') +
                ' (hora de Lima).'
          }}
          Username y DNI requieren rectificación autorizada.
        </p>
        <div class="col-12">
          <label for="bio" class="form-label">Sobre ti (opcional)</label
          ><textarea
            id="bio"
            class="form-control"
            rows="3"
            maxlength="300"
            formControlName="descripcion"
          ></textarea
          ><small>{{ form.controls.descripcion.value.length }} / 300 caracteres</small>
        </div>
        <fieldset class="col-12">
          <legend class="h5">Habilidades declaradas (hasta cinco)</legend>
          <div class="row g-2">
            @for (s of skills(); track s.id_habilidad) {
              <label class="col-sm-6"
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
          <p class="small text-secondary mt-3">
            Estas habilidades son declaraciones personales, no acreditaciones verificadas.
          </p>
        </fieldset>
        <div class="col-12">
          <button class="btn btn-primary" [disabled]="api.busy() || form.invalid">
            Guardar perfil
          </button>
        </div>
      </form>
    </section>
  }`,
})
export class ProfileEditor implements OnInit {
  api = inject(Api);
  fb = inject(FormBuilder);
  profile = signal<VolunteerProfile | null>(null);
  skills = signal<Skill[]>([]);
  selected = signal<number[]>([]);
  form = this.fb.nonNullable.group({
    nombre: ['', Validators.required],
    apellidos: ['', Validators.required],
    descripcion: ['', Validators.maxLength(300)],
  });
  completion = this.fb.nonNullable.group({ dni: [''], acepta_privacidad: [false] });
  ngOnInit() {
    void this.api.perform(() => this.load());
  }
  async load() {
    this.skills.set(await this.api.get('/habilidades'));
    this.apply(await this.api.get('/voluntario/perfil'));
  }
  apply(p: VolunteerProfile) {
    this.profile.set(p);
    this.form.patchValue({ nombre: p.nombre, apellidos: p.apellidos, descripcion: p.descripcion });
    this.selected.set(p.habilidades.map((s) => s.id_habilidad));
    this.api.user.set(p);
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
  canComplete() {
    const v = this.completion.getRawValue();
    return v.acepta_privacidad && (this.profile()?.tiene_dni || /^[0-9]{8}$/.test(v.dni));
  }
  complete() {
    if (!this.canComplete()) return;
    const v = this.completion.getRawValue();
    void this.api.perform(async () => {
      this.apply(
        await this.api.change('POST', '/voluntario/perfil/completar', {
          acepta_privacidad: v.acepta_privacidad,
          ...(this.profile()?.tiene_dni ? {} : { dni: v.dni }),
        }),
      );
      this.completion.reset();
    }, 'Perfil completado.');
  }
  save() {
    if (this.form.invalid) return;
    void this.api.perform(
      async () =>
        this.apply(
          await this.api.change('PUT', '/voluntario/perfil', {
            ...this.form.getRawValue(),
            habilidades: this.selected(),
          }),
        ),
      'Perfil actualizado.',
    );
  }
}
