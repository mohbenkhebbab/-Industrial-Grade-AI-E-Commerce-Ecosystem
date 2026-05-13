import { Component, inject } from '@angular/core';
import { CommonModule } from '@angular/common';
import { RouterLink } from '@angular/router';
import { FormsModule } from '@angular/forms';
import { HttpClient } from '@angular/common/http';
import { CartService } from '../services/cart.service';

@Component({
  selector: 'app-cart',
  standalone: true,
  imports: [CommonModule, RouterLink, FormsModule],
  styles: [`
    .cart-section { max-width: 1000px; margin: 80px auto; padding: 40px; background: var(--color-surface); border-radius: var(--radius-lg); box-shadow: var(--shadow-sm); border: 1px solid var(--color-border); min-height: 50vh;}
    .cart-title { font-family: var(--font-heading); font-size: 2.5rem; color: var(--color-sidi-blue); margin-bottom: 40px; text-align: center; }
    .empty-cart { text-align: center; padding: 60px; }
    .empty-cart p { font-size: 1.3rem; margin-bottom: 30px; font-weight: 500; color: var(--color-text-muted); }
    .cart-content { display: flex; gap: 40px; }
    .cart-items { flex: 2; }
    .cart-item { display: flex; align-items: center; gap: 20px; padding: 20px 0; border-bottom: 2px dashed var(--color-border); }
    .cart-item img { width: 100px; height: 100px; object-fit: cover; border-radius: 8px; border: 2px solid var(--color-carthage-gold); box-shadow: 0 4px 10px rgba(0,0,0,0.05); }
    .item-details h4 { margin-bottom: 8px; color: var(--color-text-main); font-family: var(--font-heading); font-size: 1.4rem; }
    .item-quantity { margin-left: auto; display: flex; align-items: center; gap: 20px; font-weight: 600; font-size: 1.1rem; }
    .quantity-controls { display: flex; align-items: center; background: white; border: 1px solid var(--color-border); border-radius: 30px; overflow: hidden; box-shadow: inset 0 2px 5px rgba(0,0,0,0.02); }
    .qty-btn { background: none; border: none; padding: 6px 14px; font-weight: bold; cursor: pointer; color: var(--color-sidi-blue); font-size: 1.2rem; transition: background 0.2s; border-radius: 0; outline: none; }
    .qty-btn:hover { background: rgba(10, 90, 151, 0.1); }
    .qty-value { padding: 0 5px; font-weight: 700; width: 35px; text-align: center; border-left: 1px solid var(--color-border); border-right: 1px solid var(--color-border); }
    .btn-remove { background: none; border: none; cursor: pointer; font-size: 1.5rem; transition: transform 0.2s ease; }
    .btn-remove:hover { transform: scale(1.2); }
    
    .cart-summary { flex: 1; background: var(--color-bg); padding: 40px 30px; border-radius: 12px; height: fit-content; text-align: center; border: 1px solid var(--color-border); }
    .cart-summary h3 { font-family: var(--font-heading); font-size: 1.8rem; color: var(--color-sidi-blue); margin-bottom: 20px; }
    .cart-summary .price { font-family: var(--font-body); font-size: 2.5rem; color: var(--color-medina-red); font-weight: 700; border-top: 1px dashed var(--color-border); border-bottom: 1px dashed var(--color-border); padding: 25px 0; margin-bottom: 30px; }

    /* Checkout Form Styles */
    .checkout-container { max-width: 600px; margin: 0 auto; background: var(--color-surface); padding: 50px; border-radius: var(--radius-lg); border: 2px solid var(--color-carthage-gold); box-shadow: var(--shadow-md); animation: fadeIn 0.4s ease; }
    .form-group { margin-bottom: 25px; text-align: left; }
    .form-group label { display: block; font-family: var(--font-body); font-weight: 600; margin-bottom: 10px; color: var(--color-text-main); font-size: 0.95rem;}
    .input-field { width: 100%; padding: 16px; font-family: var(--font-body); font-size: 1rem; border: 2px solid var(--color-border); border-radius: 8px; transition: border-color 0.3s; background: var(--color-bg); }
    .input-field:focus { outline: none; border-color: var(--color-sidi-blue); background: white; }
    .checkout-actions { display: flex; gap: 20px; margin-top: 40px; }
    .checkout-actions button { flex: 1; }

    /* Success View */
    .success-view { text-align: center; padding: 60px 40px; animation: slideUp 0.5s ease; }
    .success-icon { font-size: 5rem; margin-bottom: 20px; text-shadow: 0 10px 20px rgba(0,0,0,0.1); }
    .success-title { font-family: var(--font-heading); font-size: 3rem; color: var(--color-sidi-blue); margin-bottom: 15px; }
    .success-desc { font-size: 1.25rem; color: var(--color-text-muted); line-height: 1.6; max-width: 600px; margin: 0 auto 40px; }

    @keyframes fadeIn { from { opacity: 0; } to { opacity: 1; } }
    @keyframes slideUp { from { transform: translateY(30px); opacity: 0; } to { transform: translateY(0); opacity: 1; } }
  `],
  template: `
    <section class="cart-section">
      
      <!-- 1. CART VIEW -->
      <ng-container *ngIf="!isCheckoutMode && !orderComplete">
        <h2 class="cart-title">Votre Couffin 👋</h2>
        
        <div *ngIf="cartService.cartCount() === 0" class="empty-cart">
          <p>Votre couffin est totalement vide... Il attend vos trésors !</p>
          <button routerLink="/souk" class="btn-primary">Explorer le Souk</button>
        </div>
        
        <div *ngIf="cartService.cartCount() > 0" class="cart-content">
          <div class="cart-items">
            <div class="cart-item" *ngFor="let item of cartService.items()">
              <img [src]="item.product.image" [alt]="item.product.name">
              <div class="item-details">
                <h4>{{item.product.name}}</h4>
                <p style="color: var(--color-sidi-blue); font-weight: 700;">{{item.product.price | number:'1.2-2'}} TND</p>
              </div>
              <div class="item-quantity">
                <div class="quantity-controls">
                  <button class="qty-btn" (click)="cartService.updateQuantity(item.product.id, -1)">-</button>
                  <span class="qty-value">{{item.quantity}}</span>
                  <button class="qty-btn" (click)="cartService.updateQuantity(item.product.id, 1)">+</button>
                </div>
                <button (click)="cartService.removeFromCart(item.product.id)" class="btn-remove" title="Retirer cette pièce">🗑️</button>
              </div>
            </div>
          </div>
          <div class="cart-summary">
            <h3>Total de la sélection</h3>
            <p class="price">{{cartService.cartTotal() | number:'1.2-2'}} <small style="font-size: 1.2rem;">TND</small></p>
            <button class="btn-primary" style="width: 100%;" (click)="proceedToCheckout()">Valider la commande</button>
          </div>
        </div>
      </ng-container>

      <!-- 2. CHECKOUT FORM VIEW -->
      <div *ngIf="isCheckoutMode && !orderComplete" class="checkout-container">
        <h2 class="cart-title" style="margin-bottom: 10px;">Détails de Livraison 🚚</h2>
        <p style="text-align: center; color: var(--color-text-muted); margin-bottom: 30px;">Où devons-nous expédier vos merveilles ?</p>
        
        <div class="form-group">
          <label>Nom et Prénom</label>
          <input type="text" placeholder="Ex: Ali Ben Salem" class="input-field" [(ngModel)]="clientName">
        </div>
        <div class="form-group">
          <label>Numéro de Téléphone</label>
          <input type="tel" placeholder="Ex: 98 123 456" class="input-field">
        </div>
        <div class="form-group">
          <label>Gouvernorat</label>
          <select class="input-field">
            <option value="" disabled selected>Choisir une région...</option>
            <option>Ariana</option>
            <option>Le Bardo</option>
            <option>Sfax</option>
            <option>Sousse</option>
            <option>Tunis</option>
            <!-- Add more if needed -->
          </select>
        </div>
        <div class="form-group">
          <label>Adresse Complète</label>
          <textarea rows="3" placeholder="Avenue Habib Bourguiba..." class="input-field"></textarea>
        </div>
        
        <div class="checkout-actions">
          <button class="btn-secondary" (click)="isCheckoutMode = false">Retour au couffin</button>
          <!-- Using inline click to submit form and clear cart -->
          <button class="btn-primary" (click)="confirmOrder()">Confirmer l'achat</button>
        </div>
      </div>

      <!-- 3. SUCCESS / ORDER COMPLETE VIEW -->
      <div *ngIf="orderComplete" class="success-view">
        <div class="success-icon">✨📦✨</div>
        <h2 class="success-title">Mabrouk ! Commande Confirmée</h2>
        <div style="width: 60px; height: 4px; background: var(--color-carthage-gold); margin: 0 auto 20px;"></div>
        <p class="success-desc">
          Votre commande a été transmise à nos artisans locaux. 
          Nous préparons vos authentiques trésors et nous vous appellerons très bientôt pour finaliser la livraison.
        </p>
        <button routerLink="/souk" class="btn-primary" style="margin-top:20px; padding: 18px 50px;">Retour au Souk</button>
      </div>

    </section>
  `
})
export class CartComponent {
  cartService = inject(CartService);
  http = inject(HttpClient);

  isCheckoutMode = false;
  orderComplete = false;
  clientName = '';

  proceedToCheckout() {
    this.isCheckoutMode = true;
  }

  confirmOrder() {
    if (!this.clientName.trim()) {
      this.clientName = 'Client Anonyme';
    }

    const items = this.cartService.items();
    items.forEach(item => {
      const payload = {
        client_name: this.clientName,
        product_name: item.product.name,
        quantity: item.quantity,
        total_price: item.product.price * item.quantity
      };
      
      this.http.post('http://127.0.0.1:8000/api/orders', payload).subscribe({
        next: (res) => console.log('Commande sauvegardée', res),
        error: (err) => console.error('Erreur sauvegarde commande', err)
      });
    });

    this.orderComplete = true;
    this.cartService.clearCart();
  }
}
