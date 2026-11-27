export interface EatingCondition {
  id: string;
  name: string;
}

export interface UserProfile {
  preferencesText: string;
  eatingConditions: string[];
}

export const EMPTY_PROFILE: UserProfile = {
  preferencesText: '',
  eatingConditions: [],
};
