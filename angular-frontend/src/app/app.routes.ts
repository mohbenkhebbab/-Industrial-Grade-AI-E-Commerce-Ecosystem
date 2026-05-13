import { Routes } from '@angular/router';
import { HomeComponent } from './pages/home.component';
import { ShopComponent } from './pages/shop.component';
import { CartComponent } from './pages/cart.component';
import { MaalemsComponent } from './pages/maalems.component';

// Application Routes
export const routes: Routes = [
  { path: '', component: HomeComponent },
  { path: 'souk', component: ShopComponent },
  { path: 'couffin', component: CartComponent },
  { path: 'maalems', component: MaalemsComponent },
  { path: '**', redirectTo: '' }
];
