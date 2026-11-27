import { ChangeDetectionStrategy, Component, EventEmitter, Input, Output } from '@angular/core';

import { ChipComponent } from '../../../../shared/ui';
import { EatingCondition } from '../../models/profile.model';

@Component({
  selector: 'profile-condition-chips',
  imports: [ChipComponent],
  templateUrl: './condition-chips.html',
  styleUrl: './condition-chips.scss',
  changeDetection: ChangeDetectionStrategy.OnPush,
})
export class ConditionChipsComponent {
  @Input() conditions: EatingCondition[] = [];
  @Input() selectedIds: string[] = [];

  @Output() toggled = new EventEmitter<string>();
  @Output() removed = new EventEmitter<string>();

  get rows(): EatingCondition[] {
    const names = new Map(
      this.conditions.map((condition) => [condition.id, condition.name]),
    );

    for (const id of this.selectedIds) {
      if (!names.has(id)) {
        names.set(id, id);
      }
    }

    return [...names.entries()]
      .map(([id, name]) => ({ id, name }))
      .sort((a, b) => a.name.localeCompare(b.name, 'pt-BR'));
  }

  isSelected(id: string): boolean {
    return this.selectedIds.includes(id);
  }
}
