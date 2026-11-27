import { ChangeDetectionStrategy, Component, EventEmitter, Input, Output, signal } from '@angular/core';

import {
  formatDistance,
  formatRating,
  formatScore,
} from '../../../../core/formatting/format';
import {
  MEAL_CATEGORY_LABELS,
  MealCategory,
} from '../../../../core/models/schedule';
import { StarsComponent } from '../../../../shared/ui';
import { PlaceRecommendation } from '../../models/recommendation.model';

@Component({
  selector: 'recommendation-place-tile',
  imports: [StarsComponent],
  templateUrl: './place-tile.html',
  styleUrl: './place-tile.scss',
  changeDetection: ChangeDetectionStrategy.OnPush,
})
export class PlaceTileComponent {
  @Input({ required: true }) place!: PlaceRecommendation;

  @Output() selected = new EventEmitter<PlaceRecommendation>();

  readonly imageFailed = signal(false);

  get initial(): string {
    return (this.place.name?.trim().charAt(0) ?? '?').toUpperCase();
  }

  get mealLabels(): string[] {
    return (this.place.meal_categories ?? []).map(
      (category: MealCategory) => MEAL_CATEGORY_LABELS[category],
    );
  }

  get score(): string {
    return formatScore(this.place.score);
  }

  get rating(): string {
    return formatRating(this.place.rating);
  }

  get distance(): string {
    return formatDistance(this.place.distance_km);
  }

  get hasDistance(): boolean {
    return (
      this.place.distance_km != null &&
      Number.isFinite(this.place.distance_km)
    );
  }
}
