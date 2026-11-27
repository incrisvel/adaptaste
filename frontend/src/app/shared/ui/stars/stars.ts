import { ChangeDetectionStrategy, Component, Input } from '@angular/core';

@Component({
  selector: 'ui-stars',
  templateUrl: './stars.html',
  styleUrl: './stars.scss',
  changeDetection: ChangeDetectionStrategy.OnPush,
})
export class StarsComponent {
  @Input() rating: number | null | undefined = null;
  @Input() label = '';

  get stars(): boolean[] {
    const filled = Math.round(this.rating ?? 0);
    return Array.from({ length: 5 }, (_, index) => index < filled);
  }
}
