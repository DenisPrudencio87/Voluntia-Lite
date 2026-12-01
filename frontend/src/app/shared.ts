import { Component, Input } from '@angular/core';
import { CommonModule } from '@angular/common';
import { Certificate } from './models';
@Component({
  selector: 'app-state',
  standalone: true,
  template: `<span [class]="'badge rounded-pill state-' + value">{{ value }}</span>`,
})
export class State {
  @Input() value = '';
}
@Component({
  selector: 'app-certificate',
  standalone: true,
  imports: [CommonModule],
  template: ` <article class="certificate my-4" aria-label="Certificado digital">
    <p class="brand">VOLUNTIA</p>
    <p class="eyebrow">Cada acción cuenta</p>
    <h2>Certificado de participación</h2>
    <p>Otorgado a</p>
    <h3>{{ data.nombre }} {{ data.apellidos }}</h3>
    <p>
      Por su participación en <strong>{{ data.titulo }}</strong>
    </p>
    <p>Organizada por {{ data.organizacion }}</p>
    <p>
      Participación: {{ data.fecha_inicio | date: 'dd/MM/yyyy' : '-0500' }} · Emisión:
      {{ data.fecha_emision | date: 'dd/MM/yyyy' : '-0500' }}
    </p>
    <p class="code">Código: {{ data.codigo_verificacion }}</p>
    <small
      >Certificado digital de participación emitido por la plataforma académica Voluntia. No
      constituye una firma electrónica certificada ni una acreditación profesional.</small
    >
  </article>`,
})
export class CertificateView {
  @Input({ required: true }) data!: Certificate;
}
