import { Component, inject } from '@angular/core';
import { RouterLink, RouterLinkActive, RouterOutlet, Router } from '@angular/router';
import { Api } from './api.service';

@Component({
  selector: 'app-root',
  imports: [RouterLink, RouterLinkActive, RouterOutlet],
  template: `<header class="site-header">
      <nav
        class="container d-flex align-items-center flex-wrap gap-3 py-3"
        aria-label="Navegación principal"
      >
        <a class="brand me-auto" routerLink="/">voluntia<span>●</span></a>
        <a routerLink="/actividades" routerLinkActive="active">Actividades</a>
        <a routerLink="/verificar-certificado" routerLinkActive="active">Verificar certificado</a>
        @if (api.user()) {
          <a [routerLink]="api.panel()" class="btn btn-primary">Mi panel</a
          ><button class="btn btn-outline-secondary" (click)="logout()" [disabled]="api.busy()">
            Salir
          </button>
        } @else {
          @if (api.config().registro_habilitado) {
            <a routerLink="/registro">Crear cuenta</a>
          }
          <a routerLink="/acceso" class="btn btn-primary">Iniciar sesión</a>
        }
      </nav>
    </header>
    <main class="container py-4" id="contenido">
      @if (api.message()) {
        <div
          role="alert"
          class="alert"
          [class.alert-danger]="api.failed()"
          [class.alert-success]="!api.failed()"
        >
          {{ api.message()
          }}<button
            type="button"
            class="btn-close float-end"
            aria-label="Cerrar mensaje"
            (click)="api.message.set('')"
          ></button>
        </div>
      }
      @if (api.busy()) {
        <p role="status" class="text-secondary">Procesando…</p>
      }
      <router-outlet />
    </main>
    <footer class="container py-4 border-top mt-5 d-flex flex-wrap justify-content-between gap-2">
      <span class="brand">voluntia</span><span>Cada acción cuenta. · Huancayo, Perú</span
      ><a href="/docs">API / Swagger</a>
    </footer>`,
})
export class App {
  api = inject(Api);
  router = inject(Router);
  logout() {
    void this.api.perform(async () => {
      await this.api.change('POST', '/auth/logout');
      this.api.user.set(null);
      await this.router.navigateByUrl('/');
    });
  }
}
