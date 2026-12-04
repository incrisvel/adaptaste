import { ChangeDetectionStrategy, Component } from '@angular/core';

/** Barra que mostra o peso da relevância do texto frente às prioridades do usuário. */
@Component({
  selector: 'about-weights',
  templateUrl: './about-weights.html',
  styleUrl: './about-weights.scss',
  changeDetection: ChangeDetectionStrategy.OnPush,
})
export class AboutWeightsComponent {}
