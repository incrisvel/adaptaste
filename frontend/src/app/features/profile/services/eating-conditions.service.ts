import { HttpClient } from '@angular/common/http';
import { Injectable, inject } from '@angular/core';
import { Observable } from 'rxjs';

import { API_BASE_URL } from '../../../core/api/api.config';
import { EatingCondition } from '../models/profile.model';

@Injectable({ providedIn: 'root' })
export class EatingConditionsService {
  private readonly http = inject(HttpClient);

  list(): Observable<EatingCondition[]> {
    return this.http.get<EatingCondition[]>(
      `${API_BASE_URL}/eating-conditions`,
    );
  }
}
