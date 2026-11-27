import { ChangeDetectionStrategy, Component, forwardRef, Input } from '@angular/core';
import { NG_VALUE_ACCESSOR } from '@angular/forms';

import { ValueAccessorBase } from '../control-value-accessor';

@Component({
  selector: 'ui-slider',
  templateUrl: './slider.html',
  styleUrl: './slider.scss',
  changeDetection: ChangeDetectionStrategy.OnPush,
  providers: [
    {
      provide: NG_VALUE_ACCESSOR,
      useExisting: forwardRef(() => SliderComponent),
      multi: true,
    },
  ],
})
export class SliderComponent extends ValueAccessorBase<number> {
  @Input() label = '';
  @Input() min = 1;
  @Input() max = 5;
  @Input() step = 1;

  handleInput(event: Event): void {
    this.emit(Number((event.target as HTMLInputElement).value));
  }
}
