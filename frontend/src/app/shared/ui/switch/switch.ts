import { ChangeDetectionStrategy, Component, forwardRef, Input } from '@angular/core';
import { NG_VALUE_ACCESSOR } from '@angular/forms';

import { ValueAccessorBase } from '../control-value-accessor';

@Component({
  selector: 'ui-switch',
  templateUrl: './switch.html',
  styleUrl: './switch.scss',
  changeDetection: ChangeDetectionStrategy.OnPush,
  providers: [
    {
      provide: NG_VALUE_ACCESSOR,
      useExisting: forwardRef(() => SwitchComponent),
      multi: true,
    },
  ],
})
export class SwitchComponent extends ValueAccessorBase<boolean> {
  @Input() label = '';
  @Input() ariaLabel: string | null = null;

  toggle(): void {
    if (!this.disabled) {
      this.emit(!this.value);
    }
  }
}
