import { ChangeDetectionStrategy, Component, OnInit, inject, signal } from '@angular/core';
import { FormsModule } from '@angular/forms';

import {
  ButtonComponent,
  TextAreaComponent,
} from '../../../../shared/ui';
import { ConditionChipsComponent } from '../../components/condition-chips/condition-chips';
import { ProfileStore } from '../../state/profile.store';

@Component({
  selector: 'app-profile-page',
  imports: [
    FormsModule,
    ButtonComponent,
    TextAreaComponent,
    ConditionChipsComponent,
  ],
  templateUrl: './profile-page.html',
  styleUrl: './profile-page.scss',
  changeDetection: ChangeDetectionStrategy.OnPush,
})
export class ProfilePage implements OnInit {
  private readonly store = inject(ProfileStore);

  readonly preferencesText = signal(this.store.profile().preferencesText);
  readonly selectedConditions = signal<string[]>([
    ...this.store.profile().eatingConditions,
  ]);
  readonly savedMessage = signal('');

  readonly conditions = this.store.conditions;
  readonly conditionsLoading = this.store.conditionsLoading;
  readonly conditionsError = this.store.conditionsError;

  ngOnInit(): void {
    void this.store.loadConditions();
  }

  updatePreferences(value: string): void {
    this.preferencesText.set(value);
    this.savedMessage.set('');
  }

  toggleCondition(id: string): void {
    this.selectedConditions.update((current) =>
      current.includes(id)
        ? current.filter((condition) => condition !== id)
        : [...current, id],
    );
    this.savedMessage.set('');
  }

  removeCondition(id: string): void {
    this.selectedConditions.update((current) =>
      current.filter((condition) => condition !== id),
    );
    this.savedMessage.set('');
  }

  save(): void {
    const preferencesText = this.preferencesText().trim();

    this.store.save({
      preferencesText,
      eatingConditions: this.selectedConditions(),
    });
    this.preferencesText.set(preferencesText);
    this.savedMessage.set('Perfil salvo neste dispositivo.');
  }

  clear(): void {
    this.store.clear();
    this.preferencesText.set('');
    this.selectedConditions.set([]);
    this.savedMessage.set('Perfil limpo.');
  }

  retryConditions(): void {
    void this.store.loadConditions();
  }
}
