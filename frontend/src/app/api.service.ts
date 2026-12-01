import { Injectable, inject, signal } from '@angular/core';
import { HttpClient, HttpErrorResponse } from '@angular/common/http';
import { firstValueFrom } from 'rxjs';
import { User, PublicConfig } from './models';

@Injectable({ providedIn: 'root' })
export class Api {
  private http = inject(HttpClient);
  user = signal<User | null>(null);
  config = signal<PublicConfig>({
    registro_habilitado: false,
    imagen_hosts: [],
    version_privacidad: '',
  });
  message = signal('');
  failed = signal(false);
  busy = signal(false);
  private pending = 0;
  get<T>(path: string) {
    return firstValueFrom(this.http.get<T>('/api/v1' + path));
  }
  async change<T>(method: string, path: string, body: unknown = {}) {
    const token = await this.get<{ csrf_token: string }>('/auth/csrf');
    return firstValueFrom(
      this.http.request<T>(method, '/api/v1' + path, {
        body,
        headers: { 'X-CSRF-Token': token.csrf_token },
      }),
    );
  }
  async restore() {
    try {
      this.config.set(await this.get<PublicConfig>('/configuracion'));
    } catch {
      /* Fallo seguro: sin registro ni imágenes externas. */
    }
    try {
      this.user.set(await this.get<User>('/auth/me'));
    } catch {
      this.user.set(null);
    }
  }
  async perform(task: () => Promise<unknown>, success = '') {
    this.pending++;
    this.busy.set(true);
    this.message.set('');
    this.failed.set(false);
    try {
      await task();
      this.message.set(success);
    } catch (error) {
      this.failed.set(true);
      if (error instanceof HttpErrorResponse) {
        const detail = error.error?.detail;
        this.message.set(
          typeof detail === 'string'
            ? detail
            : error.status === 0
              ? 'No se pudo conectar con el servidor.'
              : 'Revise los campos y vuelva a intentar.',
        );
        if (error.status === 401) this.user.set(null);
      } else this.message.set('No se pudo completar la operación.');
    } finally {
      this.pending--;
      this.busy.set(this.pending > 0);
    }
  }
  panel() {
    return this.user()?.rol === 'administrador' ? '/panel/admin' : '/panel/' + this.user()?.rol;
  }
}
