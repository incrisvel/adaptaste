import { ChangeDetectionStrategy, Component, Input } from '@angular/core';

import { AboutStep } from '../../models/about.model';

@Component({
  selector: 'about-steps',
  templateUrl: './about-steps.html',
  styleUrl: './about-steps.scss',
  changeDetection: ChangeDetectionStrategy.OnPush,
})
export class AboutStepsComponent {
  @Input({ required: true }) steps: AboutStep[] = [];
}
