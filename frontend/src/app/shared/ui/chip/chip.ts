import { ChangeDetectionStrategy, Component, EventEmitter, Input, Output } from '@angular/core';

@Component({
  selector: 'ui-chip',
  templateUrl: './chip.html',
  styleUrl: './chip.scss',
  changeDetection: ChangeDetectionStrategy.OnPush,
})
export class ChipComponent {
  @Input() label = '';
  @Input() selected = false;
  @Input() removable = false;
  @Input() disabled = false;

  @Output() toggled = new EventEmitter<void>();
  @Output() removed = new EventEmitter<void>();

  toggle(): void {
    if (!this.disabled) {
      this.toggled.emit();
    }
  }

  remove(event: Event): void {
    event.stopPropagation();

    if (!this.disabled) {
      this.removed.emit();
    }
  }
}
