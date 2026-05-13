import { Injectable, signal, computed } from '@angular/core';

export interface CartItem {
  product: any;
  quantity: number;
}

@Injectable({ providedIn: 'root' })
export class CartService {
  items = signal<CartItem[]>([]);

  cartCount = computed(() => this.items().reduce((acc, item) => acc + item.quantity, 0));
  cartTotal = computed(() => this.items().reduce((acc, item) => acc + (item.product.price * item.quantity), 0));
  
  addToCart(product: any) {
    this.items.update(items => {
      const existing = items.find(i => i.product.id === product.id);
      if (existing) {
        existing.quantity += 1;
        return [...items];
      }
      return [...items, { product, quantity: 1 }];
    });
  }

  updateQuantity(productId: number, difference: number) {
    this.items.update(items => items.map(item => {
      if (item.product.id === productId) {
        const newQty = item.quantity + difference;
        return { ...item, quantity: newQty > 0 ? newQty : 1 };
      }
      return item;
    }));
  }

  removeFromCart(productId: number) {
    this.items.update(items => items.filter(i => i.product.id !== productId));
  }

  clearCart() {
    this.items.set([]);
  }
}
