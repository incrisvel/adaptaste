export type Weekday =
  | 'monday'
  | 'tuesday'
  | 'wednesday'
  | 'thursday'
  | 'friday'
  | 'saturday'
  | 'sunday';

export type MealCategory = 'breakfast' | 'lunch' | 'snack' | 'dinner';

export const WEEKDAYS: readonly Weekday[] = [
  'monday',
  'tuesday',
  'wednesday',
  'thursday',
  'friday',
  'saturday',
  'sunday',
];

export const MEAL_CATEGORIES: readonly MealCategory[] = [
  'breakfast',
  'lunch',
  'snack',
  'dinner',
];

export const WEEKDAY_LABELS: Record<Weekday, string> = {
  monday: 'Segunda-feira',
  tuesday: 'Terça-feira',
  wednesday: 'Quarta-feira',
  thursday: 'Quinta-feira',
  friday: 'Sexta-feira',
  saturday: 'Sábado',
  sunday: 'Domingo',
};

export const MEAL_CATEGORY_LABELS: Record<MealCategory, string> = {
  breakfast: 'Café da manhã',
  lunch: 'Almoço',
  snack: 'Lanche',
  dinner: 'Jantar',
};

export const WEEKDAY_OPTIONS = WEEKDAYS.map((value) => ({
  value,
  label: WEEKDAY_LABELS[value],
}));

export const MEAL_CATEGORY_OPTIONS = MEAL_CATEGORIES.map((value) => ({
  value,
  label: MEAL_CATEGORY_LABELS[value],
}));

export function todayWeekday(now: Date = new Date()): Weekday {
  const index = now.getDay();
  return WEEKDAYS[(index + 6) % 7];
}

export function currentTime(now: Date = new Date()): string {
  return `${String(now.getHours()).padStart(2, '0')}:${String(
    now.getMinutes(),
  ).padStart(2, '0')}`;
}
