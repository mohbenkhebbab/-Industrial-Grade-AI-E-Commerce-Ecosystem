import { Component } from '@angular/core';
import { RouterLink } from '@angular/router';

@Component({
  selector: 'app-home',
  standalone: true,
  imports: [RouterLink],
  template: `
    <header class="hero-section">
      <div class="arch-frame">
        <div class="hero-content">
          <div class="tunisia-badge">
            <img src="https://upload.wikimedia.org/wikipedia/commons/c/ce/Flag_of_Tunisia.svg" width="20" alt="TN"> Pur Artisanat
          </div>
          <h1 class="arabic-title">الأصالة التونسية</h1>
          <h1>Le Merveilleux Héritage de la Tunisie</h1>
          <p>Des ruelles historiques de la Médina aux majestueuses portes bleues de Sidi Bou Saïd, plongez dans le luxe et l'authenticité de notre artisanat ancestral.</p>
          <button class="btn-primary" routerLink="/souk">Franchir les portes du Souk</button>
        </div>
      </div>
    </header>
  `
})
export class HomeComponent {}
