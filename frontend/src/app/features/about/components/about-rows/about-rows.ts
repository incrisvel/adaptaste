import { ChangeDetectionStrategy, Component, Input } from '@angular/core';

import { AboutRow } from '../../models/about.model';

@Component({
  selector: 'about-rows',
  templateUrl: './about-rows.html',
  styleUrl: './about-rows.scss',
  changeDetection: ChangeDetectionStrategy.OnPush,
})
export class AboutRowsComponent {
  @Input({ required: true }) rows: AboutRow[] = [];
}
