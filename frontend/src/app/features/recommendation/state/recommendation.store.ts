import { Injectable, computed, inject, signal } from '@angular/core';
import { firstValueFrom } from 'rxjs';

import {
  currentTime,
  MealCategory,
  todayWeekday,
  Weekday,
} from '../../../core/models/schedule';
import {
  GeolocationService,
  UserLocation,
} from '../../../core/geolocation/geolocation.service';
import { UserProfile } from '../../profile/models/profile.model';
import {
  DEFAULT_PRIORITIES,
  PlaceRecommendation,
  PriorityKey,
  RecommendationPriorities,
  RecommendationRequest,
} from '../models/recommendation.model';
import { RecommendationService } from '../services/recommendation.service';

@Injectable({ providedIn: 'root' })
export class RecommendationStore {
  private readonly service = inject(RecommendationService);
  private readonly geolocation = inject(GeolocationService);

  readonly results = signal<PlaceRecommendation[]>([]);
  readonly loading = signal(false);
  readonly error = signal(false);

  readonly query = signal('');
  readonly priorities = signal<RecommendationPriorities>({
    ...DEFAULT_PRIORITIES,
  });
  readonly mealCategories = signal<MealCategory[]>([]);
  readonly openNow = signal(false);
  readonly dayOfWeek = signal<Weekday | null>(null);
  readonly time = signal<string | null>(null);
  readonly location = signal<UserLocation | null>(null);

  readonly activeFilterCount = computed(() => {
    let count = 0;

    if (this.mealCategories().length) {
      count += 1;
    }

    if (this.openNow() || this.dayOfWeek() || this.time()) {
      count += 1;
    }

    const priorities = this.priorities();
    const changed = (Object.keys(DEFAULT_PRIORITIES) as PriorityKey[]).some(
      (key) => priorities[key] !== DEFAULT_PRIORITIES[key],
    );

    if (changed) {
      count += 1;
    }

    return count;
  });

  private requestId = 0;

  setQuery(query: string): void {
    this.query.set(query);
  }

  setPriority(key: PriorityKey, value: number): void {
    this.priorities.update((priorities) => ({
      ...priorities,
      [key]: value,
    }));
  }

  toggleMealCategory(category: MealCategory): void {
    this.mealCategories.update((current) =>
      current.includes(category)
        ? current.filter((item) => item !== category)
        : [...current, category],
    );
  }

  setOpenNow(openNow: boolean): void {
    this.openNow.set(openNow);

    if (!openNow) {
      this.dayOfWeek.set(null);
      this.time.set(null);
    }
  }

  setDayOfWeek(day: string): void {
    this.dayOfWeek.set(day ? (day as Weekday) : null);
  }

  setTime(time: string): void {
    this.time.set(time || null);
  }

  resetFilters(): void {
    this.priorities.set({ ...DEFAULT_PRIORITIES });
    this.mealCategories.set([]);
    this.openNow.set(false);
    this.dayOfWeek.set(null);
    this.time.set(null);
  }

  async initialize(profile: UserProfile): Promise<void> {
    await this.search(profile);

    const location = await this.geolocation.getCurrentPosition();

    if (location) {
      this.location.set(location);
      await this.search(profile);
    }
  }

  async search(profile: UserProfile): Promise<void> {
    const requestId = ++this.requestId;
    this.loading.set(true);
    this.error.set(false);

    try {
      const results = await firstValueFrom(
        this.service.recommend(this.request(profile), this.query()),
      );

      if (requestId === this.requestId) {
        this.results.set(results);
      }
    } catch {
      if (requestId === this.requestId) {
        this.error.set(true);
      }
    } finally {
      if (requestId === this.requestId) {
        this.loading.set(false);
      }
    }
  }

  private request(profile: UserProfile): RecommendationRequest {
    const now = new Date();
    const location = this.location();

    return {
      profile: {
        eating_conditions: [...profile.eatingConditions],
        eating_summary: profile.preferencesText.trim() || null,
      },
      search: {
        preferences_text: '',
        meal_categories: [...this.mealCategories()],
      },
      priorities: { ...this.priorities() },
      location: location
        ? {
            latitude: String(location.latitude),
            longitude: String(location.longitude),
          }
        : null,
      day_of_week: this.openNow() ? todayWeekday(now) : this.dayOfWeek(),
      time: this.openNow() ? currentTime(now) : this.time() || null,
    };
  }
}
