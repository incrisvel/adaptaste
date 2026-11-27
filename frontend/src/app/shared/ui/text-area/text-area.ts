import { ChangeDetectionStrategy, Component, forwardRef, Input } from '@angular/core';
import { NG_VALUE_ACCESSOR } from '@angular/forms';

import { ValueAccessorBase } from '../control-value-accessor';

@Component({
  selector: 'ui-text-area',
  templateUrl: './text-area.html',
  styleUrl: './text-area.scss',
  changeDetection: ChangeDetectionStrategy.OnPush,
  providers: [
    {
      provide: NG_VALUE_ACCESSOR,
      useExisting: forwardRef(() => TextAreaComponent),
      multi: true,
    },
  ],
})
export class TextAreaComponent extends ValueAccessorBase<string> {
  @Input() label = '';
  @Input() placeholder = '';
  @Input() rows = 6;

  handleInput(event: Event): void {
    this.emit((event.target as HTMLTextAreaElement).value);
  }
}
