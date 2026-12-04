import { Routes } from '@angular/router';

export const routes: Routes = [
  {
    path: '',
    title: 'Recomendações | AdapTaste',
    loadComponent: () =>
      import('./features/recommendation/pages/recommendation-page/recommendation-page').then(
        (module) => module.RecommendationPage,
      ),
  },
  {
    path: 'profile',
    title: 'Perfil alimentar | AdapTaste',
    loadComponent: () =>
      import('./features/profile/pages/profile-page/profile-page').then(
        (module) => module.ProfilePage,
      ),
  },
  {
    path: 'about',
    title: 'Sobre | AdapTaste',
    loadComponent: () =>
      import('./features/about/pages/about-page/about-page').then((module) => module.AboutPage),
  },
  { path: '**', redirectTo: '' },
];
