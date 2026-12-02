import { Component, Input, OnChanges, inject } from '@angular/core';
import { Api } from './api.service';
import { allowedImage } from './form-validators';

@Component({
  selector: 'app-activity-image',
  standalone: true,
  template: `<img
    class="activity-image"
    [src]="source()"
    [alt]="alt"
    [attr.loading]="eager ? 'eager' : 'lazy'"
    referrerpolicy="no-referrer"
    decoding="async"
    (error)="failed = true"
  />`,
})
export class ActivityImage implements OnChanges {
  api = inject(Api);
  @Input() url: string | null = null;
  @Input() category = 1;
  @Input() alt = 'Actividad de voluntariado';
  @Input() eager = false;
  failed = false;
  ngOnChanges() {
    this.failed = false;
  }
  source() {
    return !this.failed && this.url && allowedImage(this.url, this.api.config().imagen_hosts)
      ? this.url
      : '/images/categoria-' + ([1, 2, 3, 4].includes(this.category) ? this.category : 1) + '.svg';
  }
}
