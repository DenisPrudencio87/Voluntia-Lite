import { AbstractControl, ValidationErrors } from '@angular/forms';

export function dateOrder(control: AbstractControl): ValidationErrors | null {
  const start = control.get('fecha_inicio')?.value;
  const end = control.get('fecha_fin')?.value;
  if (!start || !end) return null;
  const a = new Date(start).getTime(),
    b = new Date(end).getTime();
  return !Number.isFinite(a) || !Number.isFinite(b) || b <= a ? { dateOrder: true } : null;
}
export function matchingPasswords(control: AbstractControl): ValidationErrors | null {
  return control.get('password')?.value === control.get('password_confirmation')?.value
    ? null
    : { passwordMismatch: true };
}
export function allowedImage(value: string | null | undefined, hosts: string[]): boolean {
  if (!value) return true;
  try {
    if (/[\s\\]/.test(value) || /[\u0000-\u001f]/.test(value)) return false;
    const url = new URL(value);
    return (
      url.protocol === 'https:' &&
      !url.username &&
      !url.password &&
      (!url.port || url.port === '443') &&
      !url.hostname.includes(':') &&
      !/^[0-9.]+$/.test(url.hostname) &&
      url.hostname !== 'localhost' &&
      !url.hostname.endsWith('.localhost') &&
      hosts.includes(url.hostname.toLowerCase())
    );
  } catch {
    return false;
  }
}
