import { Overlay, OverlayRef } from '@angular/cdk/overlay';
import { ComponentPortal } from '@angular/cdk/portal';
import {
  ChangeDetectionStrategy,
  Component,
  ElementRef,
  OnDestroy,
  OnInit,
  ViewChild,
  computed,
  inject,
} from '@angular/core';
import { FormsModule } from '@angular/forms';
import { RouterLink } from '@angular/router';

import { ButtonComponent, InputComponent } from '../../../../shared/ui';
import { ProfileStore } from '../../../profile/state/profile.store';
import { FiltersPanelComponent } from '../../components/filters-panel/filters-panel';
import { PlaceTileComponent } from '../../components/place-tile/place-tile';
import { RecommendationStore } from '../../state/recommendation.store';

@Component({
  selector: 'app-recommendation-page',
  imports: [
    FormsModule,
    RouterLink,
    ButtonComponent,
    InputComponent,
    PlaceTileComponent,
  ],
  templateUrl: './recommendation-page.html',
  styleUrl: './recommendation-page.scss',
  changeDetection: ChangeDetectionStrategy.OnPush,
})
export class RecommendationPage implements OnInit, OnDestroy {
  private readonly profileStore = inject(ProfileStore);
  private readonly overlay = inject(Overlay);

  readonly store = inject(RecommendationStore);
  readonly profile = this.profileStore.profile;
  readonly conditionCount = computed(
    () => this.profile().eatingConditions.length,
  );

  @ViewChild('filtersTrigger')
  private filtersTrigger?: ElementRef<HTMLElement>;

  private overlayRef: OverlayRef | null = null;
  private closeTimer: ReturnType<typeof setTimeout> | null = null;

  ngOnInit(): void {
    void this.store.initialize(this.profile());
  }

  ngOnDestroy(): void {
    if (this.closeTimer) {
      clearTimeout(this.closeTimer);
    }

    this.overlayRef?.dispose();
    this.overlayRef = null;
  }

  submitSearch(): void {
    void this.store.search(this.profile());
  }

  openFilters(): void {
    if (this.overlayRef || !this.filtersTrigger) {
      return;
    }

    const positionStrategy = this.overlay
      .position()
      .flexibleConnectedTo(this.filtersTrigger.nativeElement)
      .withPositions([
        {
          originX: 'end',
          originY: 'bottom',
          overlayX: 'end',
          overlayY: 'top',
          offsetY: 10,
        },
        {
          originX: 'end',
          originY: 'top',
          overlayX: 'end',
          overlayY: 'bottom',
          offsetY: -10,
        },
      ])
      .withPush(true)
      .withViewportMargin(16);

    const overlayRef = this.overlay.create({
      positionStrategy,
      scrollStrategy: this.overlay.scrollStrategies.reposition(),
      hasBackdrop: true,
      backdropClass: 'filters-backdrop',
      panelClass: 'filters-panel-pane',
    });

    this.overlayRef = overlayRef;

    const panel = overlayRef.attach(
      new ComponentPortal(FiltersPanelComponent),
    ).instance;

    panel.closed.subscribe(() => this.closeFilters());
    panel.applied.subscribe(() => {
      this.closeFilters();
      void this.store.search(this.profile());
    });

    overlayRef.backdropClick().subscribe(() => this.closeFilters());
    overlayRef.keydownEvents().subscribe((event) => {
      if (event.key === 'Escape') {
        this.closeFilters();
      }
    });

    requestAnimationFrame(() => {
      overlayRef.overlayElement.classList.add('is-open');
    });
  }

  private closeFilters(): void {
    const overlayRef = this.overlayRef;

    if (!overlayRef || this.closeTimer) {
      return;
    }

    overlayRef.overlayElement.classList.remove('is-open');
    overlayRef.overlayElement.classList.add('is-closing');

    this.closeTimer = setTimeout(() => {
      overlayRef.dispose();
      this.overlayRef = null;
      this.closeTimer = null;
    }, 170);
  }
}
