import { A11yModule } from '@angular/cdk/a11y';
import { ChangeDetectionStrategy, Component, EventEmitter, Output, inject } from '@angular/core';
import { FormsModule } from '@angular/forms';

import {
  MEAL_CATEGORY_OPTIONS,
  MealCategory,
  WEEKDAY_OPTIONS,
} from '../../../../core/models/schedule';
import {
  ButtonComponent,
  ChipComponent,
  InputComponent,
  SelectComponent,
  SliderComponent,
  SwitchComponent,
} from '../../../../shared/ui';
import { PriorityKey } from '../../models/recommendation.model';
import { RecommendationStore } from '../../state/recommendation.store';

@Component({
  selector: 'recommendation-filters-panel',
  imports: [
    A11yModule,
    FormsModule,
    ButtonComponent,
    ChipComponent,
    InputComponent,
    SelectComponent,
    SliderComponent,
    SwitchComponent,
  ],
  templateUrl: './filters-panel.html',
  styleUrl: './filters-panel.scss',
  changeDetection: ChangeDetectionStrategy.OnPush,
})
export class FiltersPanelComponent {
  readonly store = inject(RecommendationStore);

  readonly weekdayOptions = [
    { value: '', label: 'Qualquer dia' },
    ...WEEKDAY_OPTIONS,
  ];
  readonly mealOptions = MEAL_CATEGORY_OPTIONS;

  @Output() applied = new EventEmitter<void>();
  @Output() closed = new EventEmitter<void>();

  setPriority(key: PriorityKey, value: number): void {
    this.store.setPriority(key, Number(value));
  }

  isMealSelected(category: MealCategory): boolean {
    return this.store.mealCategories().includes(category);
  }

  reset(): void {
    this.store.resetFilters();
  }
}
