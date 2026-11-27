import { Injectable } from '@angular/core';

import { EMPTY_PROFILE, UserProfile } from '../models/profile.model';

const STORAGE_KEY = 'adaptaste.profile.v1';

@Injectable({ providedIn: 'root' })
export class ProfileStorageService {
  load(): UserProfile {
    try {
      const raw = localStorage.getItem(STORAGE_KEY);

      if (!raw) {
        return { ...EMPTY_PROFILE };
      }

      const parsed = JSON.parse(raw) as Partial<UserProfile>;

      return {
        preferencesText:
          typeof parsed.preferencesText === 'string'
            ? parsed.preferencesText
            : '',
        eatingConditions: Array.isArray(parsed.eatingConditions)
          ? parsed.eatingConditions.filter(
              (condition): condition is string => typeof condition === 'string',
            )
          : [],
      };
    } catch {
      return { ...EMPTY_PROFILE };
    }
  }

  save(profile: UserProfile): void {
    try {
      localStorage.setItem(STORAGE_KEY, JSON.stringify(profile));
    } catch {}
  }

  clear(): void {
    try {
      localStorage.removeItem(STORAGE_KEY);
    } catch {}
  }
}
