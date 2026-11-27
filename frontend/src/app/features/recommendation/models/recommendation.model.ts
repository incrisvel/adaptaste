import type { MealCategory, Weekday } from '../../../core/models/schedule';

export interface RecommendationPriorities {
  distance: number;
  dietary_suitability: number;
  rating: number;
  meal_time: number;
}

export type PriorityKey = keyof RecommendationPriorities;

export interface RecommendationCriteria {
  relevance?: number | null;
  dietary_suitability?: number | null;
  distance?: number | null;
  rating?: number | null;
  meal_time?: number | null;
}

export interface RecommendationMechanism {
  place_id: string;
  position: number;
  score: number;
  [key: string]: unknown;
}

export interface PlaceCoordinates {
  type: 'Point';
  coordinates: [number, number];
}

export interface PlaceRecommendation {
  place_id: string;
  name: string | null;
  score: number;
  coverage: number;
  mechanisms: Record<string, RecommendationMechanism>;
  position: number;
  criteria?: RecommendationCriteria;
  distance_km?: number | null;
  rating?: number | null;
  image_url?: string | null;
  address?: string | null;
  coordinates?: PlaceCoordinates | null;
  meal_categories?: MealCategory[] | null;
  reviews_indexed?: number | null;
}

export interface RecommendationRequest {
  profile: {
    eating_conditions: string[];
    eating_summary: string | null;
  };
  search: {
    preferences_text: string;
    meal_categories: MealCategory[];
  };
  priorities: RecommendationPriorities;
  location: {
    latitude: string;
    longitude: string;
  } | null;
  day_of_week: Weekday | null;
  time: string | null;
}

export const DEFAULT_PRIORITIES: RecommendationPriorities = {
  distance: 3,
  dietary_suitability: 3,
  rating: 3,
  meal_time: 3,
};
