import { Injectable, inject, signal } from '@angular/core';
import { firstValueFrom } from 'rxjs';

import {
  EMPTY_PROFILE,
  EatingCondition,
  UserProfile,
} from '../models/profile.model';
import { EatingConditionsService } from '../services/eating-conditions.service';
import { ProfileStorageService } from '../services/profile-storage.service';

@Injectable({ providedIn: 'root' })
export class ProfileStore {
  private readonly storage = inject(ProfileStorageService);
  private readonly conditionsService = inject(EatingConditionsService);

  readonly profile = signal<UserProfile>(this.storage.load());
  readonly conditions = signal<EatingCondition[]>([]);
  readonly conditionsLoading = signal(false);
  readonly conditionsError = signal(false);

  save(profile: UserProfile): void {
    const normalized: UserProfile = {
      preferencesText: profile.preferencesText.trim(),
      eatingConditions: [...new Set(profile.eatingConditions)],
    };

    this.storage.save(normalized);
    this.profile.set(normalized);
  }

  clear(): void {
    this.storage.clear();
    this.profile.set({ ...EMPTY_PROFILE });
  }

  async loadConditions(): Promise<void> {
    if (this.conditionsLoading()) {
      return;
    }

    this.conditionsLoading.set(true);
    this.conditionsError.set(false);

    try {
      this.conditions.set(await firstValueFrom(this.conditionsService.list()));
    } catch {
      this.conditionsError.set(true);
    } finally {
      this.conditionsLoading.set(false);
    }
  }
}
