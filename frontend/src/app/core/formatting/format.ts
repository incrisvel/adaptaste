export function formatDistance(distanceKm: number | null | undefined): string {
  if (distanceKm == null || !Number.isFinite(distanceKm)) {
    return '—';
  }

  if (distanceKm < 1) {
    return `${Math.max(1, Math.round(distanceKm * 1000))} m`;
  }

  return `${distanceKm.toFixed(1).replace('.', ',')} km`;
}

export function formatScore(score: number | null | undefined): string {
  const value = Math.min(Math.max(score ?? 0, 0), 1);
  return `${Math.round(value * 100)}%`;
}

export function formatRating(rating: number | null | undefined): string {
  if (rating == null || !Number.isFinite(rating)) {
    return '—';
  }

  return rating.toFixed(1).replace('.', ',');
}
