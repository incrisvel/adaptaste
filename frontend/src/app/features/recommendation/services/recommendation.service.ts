import { HttpClient, HttpParams } from '@angular/common/http';
import { Injectable, inject } from '@angular/core';
import { Observable } from 'rxjs';

import { API_BASE_URL } from '../../../core/api/api.config';
import {
  PlaceRecommendation,
  RecommendationRequest,
} from '../models/recommendation.model';

@Injectable({ providedIn: 'root' })
export class RecommendationService {
  private readonly http = inject(HttpClient);

  recommend(
    request: RecommendationRequest,
    query: string,
    limit = 12,
  ): Observable<PlaceRecommendation[]> {
    const params = new HttpParams()
      .set('k', String(limit))
      .set('q', query.trim());

    return this.http.post<PlaceRecommendation[]>(
      `${API_BASE_URL}/recommendations`,
      request,
      { params },
    );
  }
}
