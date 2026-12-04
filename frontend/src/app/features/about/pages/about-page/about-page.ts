import { ChangeDetectionStrategy, Component, inject } from '@angular/core';
import { RouterLink } from '@angular/router';

import { AboutRowsComponent } from '../../components/about-rows/about-rows';
import { AboutStepsComponent } from '../../components/about-steps/about-steps';
import { AboutWeightsComponent } from '../../components/about-weights/about-weights';
import { AboutContentService } from '../../services/about-content.service';

@Component({
  selector: 'app-about-page',
  imports: [
    RouterLink,
    AboutStepsComponent,
    AboutRowsComponent,
    AboutWeightsComponent,
  ],
  templateUrl: './about-page.html',
  styleUrl: './about-page.scss',
  changeDetection: ChangeDetectionStrategy.OnPush,
})
export class AboutPage {
  protected readonly content = inject(AboutContentService);
}
