import { ChangeDetectionStrategy, Component, forwardRef, Input } from '@angular/core';
import { NG_VALUE_ACCESSOR } from '@angular/forms';

import { ValueAccessorBase } from '../control-value-accessor';

export interface SelectOption {
  value: string;
  label: string;
}

@Component({
  selector: 'ui-select',
  templateUrl: './select.html',
  styleUrl: './select.scss',
  changeDetection: ChangeDetectionStrategy.OnPush,
  providers: [
    {
      provide: NG_VALUE_ACCESSOR,
      useExisting: forwardRef(() => SelectComponent),
      multi: true,
    },
  ],
})
export class SelectComponent extends ValueAccessorBase<string> {
  @Input() label = '';
  @Input() options: SelectOption[] = [];

  handleChange(event: Event): void {
    this.emit((event.target as HTMLSelectElement).value);
  }
}
