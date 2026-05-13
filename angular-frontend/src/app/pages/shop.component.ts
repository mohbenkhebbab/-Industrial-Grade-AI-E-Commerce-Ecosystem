import { Component, inject, OnInit } from '@angular/core';
import { CommonModule } from '@angular/common';
import { FormsModule } from '@angular/forms';
import { CartService } from '../services/cart.service';
import { ProductService, Product } from '../services/product.service';

@Component({
  selector: 'app-shop',
  standalone: true,
  imports: [CommonModule, FormsModule],
  // ... (keeping styles and template)
  styles: [`
    .category-block { margin-bottom: 60px; }
    .cat-title-arch { display: flex; align-items: center; gap: 20px; margin-bottom: 40px; }
    .cat-title-arch span { font-family: var(--font-heading); font-size: 2.2rem; color: var(--color-sidi-blue); white-space: nowrap; font-weight: 800; background: #fdfaf4; padding: 10px 30px; border-radius: 40px; border: 2px solid var(--color-carthage-gold); }
    .cat-title-arch .line { height: 2px; background: linear-gradient(to right, var(--color-carthage-gold), transparent); flex: 1; }
    
    .sub-title { font-family: var(--font-body); font-size: 0.9rem; text-transform: uppercase; letter-spacing: 0.2em; color: var(--color-text-muted); margin-bottom: 30px; padding-left: 20px; border-left: 4px solid var(--color-carthage-gold); font-weight: 800; }
    
    .connection-status { font-family: var(--font-body); font-size: 0.75rem; font-weight: 800; text-transform: uppercase; letter-spacing: 0.1em; margin-bottom: 15px; display: flex; align-items: center; justify-content: center; gap: 8px; }

    .search-container { display: flex; align-items: center; justify-content: center; margin-bottom: 30px; position: relative; max-width: 500px; margin-left: auto; margin-right: auto; }
    .search-input { width: 100%; padding: 15px 20px 15px 50px; border-radius: 30px; border: 2px solid var(--color-carthage-gold); font-family: var(--font-body); font-size: 1rem; outline: none; transition: box-shadow 0.3s; background-color: var(--color-bg); }
    .search-input:focus { box-shadow: 0 0 15px rgba(212, 175, 55, 0.4); }
    .search-icon { position: absolute; left: 20px; color: var(--color-carthage-gold); font-size: 1.2rem; }

    .category-nav { display: flex; justify-content: center; flex-wrap: wrap; gap: 15px; margin-bottom: 50px; }
    .cat-btn { background: transparent; border: 2px solid var(--color-carthage-gold); color: var(--color-sidi-blue); padding: 12px 28px; border-radius: 30px; font-family: var(--font-body); font-weight: 700; cursor: pointer; text-transform: uppercase; letter-spacing: 0.1em; transition: all 0.3s ease; font-size: 0.85rem; }
    .cat-btn:hover, .cat-btn.active { background: var(--color-carthage-gold); color: white; box-shadow: 0 4px 15px rgba(212, 175, 55, 0.3); transform: translateY(-2px); }
    
    .product-card-arch { cursor: pointer; } 

    /* Quick View Modal Styles */
    .modal-overlay {
      position: fixed; top: 0; left: 0; right: 0; bottom: 0;
      background: rgba(10, 90, 151, 0.6); /* Sidi Bou Blue Tint */
      backdrop-filter: blur(10px);
      display: flex; justify-content: center; align-items: center;
      z-index: 1000;
      animation: fadeIn 0.3s ease;
      padding: 20px;
    }
    .modal-content {
      background: var(--color-bg);
      border-radius: var(--radius-lg);
      max-width: 1100px; width: 100%; height: 75vh;
      display: flex; position: relative;
      box-shadow: 0 20px 60px rgba(0,0,0,0.5);
      overflow: hidden;
      animation: slideUp 0.4s cubic-bezier(0.16, 1, 0.3, 1);
      border: 4px solid var(--color-carthage-gold);
      border-radius: 180px 16px 16px 180px; /* Arch shape on the left! */
    }
    .modal-img {
      flex: 1;
      background-size: cover; background-position: center;
      border-right: 2px dashed var(--color-carthage-gold);
      box-shadow: inset -10px 0 20px rgba(0,0,0,0.1);
    }
    .modal-details {
      flex: 1.2; padding: 60px 50px; display: flex; flex-direction: column; overflow-y: auto; text-align: center; justify-content: center; align-items: center;
    }
    .modal-close {
      position: absolute; top: 25px; right: 30px; font-size: 3rem; background: none; border: none; cursor: pointer; color: var(--color-text-muted); z-index: 10; line-height: 1; transition: color 0.2s, transform 0.2s;
    }
    .modal-close:hover { color: var(--color-medina-red); transform: scale(1.1); }
    
    .modal-title { font-family: var(--font-heading); font-size: 2.8rem; color: var(--color-sidi-blue); margin-bottom: 20px; line-height: 1.2; }
    .modal-desc { font-size: 1.15rem; color: var(--color-text-muted); margin-bottom: 40px; line-height: 1.7; max-width: 90%; font-weight: 500;}
    .modal-price { font-size: 2.5rem; font-weight: 700; color: var(--color-medina-red); margin-bottom: 30px; }
    
    @keyframes fadeIn { from { opacity: 0; } to { opacity: 1; } }
    @keyframes slideUp { from { transform: translateY(40px) scale(0.95); opacity: 0; } to { transform: translateY(0) scale(1); opacity: 1; } }

    @media (max-width: 768px) {
      .modal-content { flex-direction: column; border-radius: var(--radius-lg); height: 90vh; }
      .modal-img { flex: none; min-height: 300px; border-right: none; border-bottom: 2px dashed var(--color-carthage-gold); }
      .modal-details { padding: 30px; }
    }

    /* Pagination Styles */
    .pagination {
      display: flex;
      justify-content: center;
      align-items: center;
      gap: 10px;
      margin-top: 50px;
      margin-bottom: 30px;
    }
    .page-btn {
      background: transparent;
      border: 2px solid var(--color-carthage-gold);
      color: var(--color-sidi-blue);
      width: 45px;
      height: 45px;
      border-radius: 50%;
      display: flex;
      justify-content: center;
      align-items: center;
      cursor: pointer;
      font-family: var(--font-body);
      font-weight: 700;
      transition: all 0.3s ease;
      font-size: 1rem;
    }
    .page-btn:hover:not(:disabled), .page-btn.active {
      background: var(--color-carthage-gold);
      color: white;
      box-shadow: 0 4px 15px rgba(212, 175, 55, 0.3);
      transform: translateY(-2px);
    }
    .page-btn:disabled {
      opacity: 0.5;
      cursor: not-allowed;
      border-color: #ccc;
      color: #999;
    }
  `],
  template: `
    <section class="products-section">
      <div class="section-header">
        <div class="zellige-divider">
          <div class="tile tile-blue"></div>
          <div class="tile tile-gold"></div>
          <div class="tile tile-blue"></div>
        </div>
        <h2 class="section-title">Les Ruelles de Bab El Souk</h2>
        <div class="connection-status" [style.color]="products.length > 1 ? '#10b981' : '#f43f5e'">
           <i class="fas" [class.fa-check-circle]="products.length > 1" [class.fa-exclamation-triangle]="products.length <= 1"></i>
           {{ products.length > 1 ? 'Connecté à la Base SQL' : 'Mode Secours Actif' }}
        </div>
        <p>Explorez nos trésors par corps de métier et par savoir-faire ancestraux.</p>
      </div>

      <div class="search-container">
        <i class="fas fa-search search-icon"></i>
        <input type="text" class="search-input" placeholder="Rechercher une merveille..." [(ngModel)]="searchTerm" (ngModelChange)="onSearchChange()">
      </div>

      <div class="category-nav">
        <button class="cat-btn" [class.active]="activeCategory === 'Tout'" (click)="setCategory('Tout')">Toutes les merveilles</button>
        <button class="cat-btn" *ngFor="let cat of categories" [class.active]="activeCategory === cat" (click)="setCategory(cat)">{{cat}}</button>
      </div>

      <!-- Organized Product Grid by Category & Subcategory -->
      <div *ngFor="let cat of displayCategories" class="category-block">
        <div class="cat-title-arch" *ngIf="activeCategory === 'Tout'">
           <span>{{cat}}</span>
           <div class="line"></div>
        </div>

        <div *ngFor="let sub of getSubcategories(cat)" class="subcategory-block">
          <h3 class="sub-title"><i class="fas fa-gem"></i> {{sub}}</h3>
          
          <div class="product-grid">
            <div class="product-card-arch" *ngFor="let product of getProducts(cat, sub)" (click)="openModal(product)">
              <div class="product-image-arch">
                <img [src]="product.image" [alt]="product.name">
                <div class="category-badge">{{product.subcategory}}</div>
              </div>
              <div class="product-info">
                <div class="arabesque-decoration"></div>
                <h3>{{product.name}}</h3>
                <div class="product-meta">
                  <span class="price">{{product.price | number:'1.2-2'}} <small>TND</small></span>
                  <span class="rating">⭐ {{product.rating}}</span>
                </div>
                <button class="btn-secondary" (click)="addToCart(product); $event.stopPropagation()">Mettre dans le couffin</button>
              </div>
            </div>
          </div>
        </div>
      </div>
      
      <!-- Quick View Product Detail Modal -->
      <div class="modal-overlay" *ngIf="selectedProduct" (click)="closeModal()">
        <div class="modal-content" (click)="$event.stopPropagation()">
          <button class="modal-close" (click)="closeModal()">&times;</button>
          <div class="modal-img" [style.backgroundImage]="'url(' + selectedProduct.image + ')'"></div>
          <div class="modal-details">
             <h2 class="modal-title">{{selectedProduct.name}}</h2>
             <div class="arabesque-decoration" style="width: 80px; height: 6px;"></div>
             
             <p class="modal-desc">{{selectedProduct.desc}}</p>
             <p class="modal-price">{{selectedProduct.price | number:'1.2-2'}} <small>TND</small></p>
             
             <button class="btn-primary" style="width: 80%; padding: 20px; font-size: 1.1rem; border-radius: 40px;" (click)="addToCart(selectedProduct); closeModal()">
               + Ajouter au couffin
             </button>
          </div>
        </div>
      </div>

      <!-- Pagination Controls -->
      <div class="pagination" *ngIf="totalPages > 1">
        <button class="page-btn" [disabled]="currentPage === 1" (click)="goToPage(currentPage - 1)">
          &laquo;
        </button>
        
        <button *ngFor="let page of pageNumbers" 
                class="page-btn" 
                [class.active]="currentPage === page" 
                (click)="goToPage(page)">
          {{page}}
        </button>

        <button class="page-btn" [disabled]="currentPage === totalPages" (click)="goToPage(currentPage + 1)">
          &raquo;
        </button>
      </div>

    </section>
  `
})
export class ShopComponent implements OnInit {
  cartService = inject(CartService);
  productService = inject(ProductService);

  products: Product[] = [];
  activeCategory = 'Tout';
  selectedProduct: any = null;

  // Pagination state
  pageSize = 12;
  currentPage = 1;

  // Search state
  searchTerm = '';

  ngOnInit() {
    this.productService.getProducts().subscribe({
      next: (data) => {
        if (Array.isArray(data) && data.length > 0) {
          this.products = data;
        } else {
          this.loadFallbacks();
        }
      },
      error: (err) => {
        console.error('Erreur API, chargement secours...', err);
        this.loadFallbacks();
      }
    });
  }

  loadFallbacks() {
    this.products = [
      { id: 999, name: "Produit de Démonstration", price: 45.0, category: "Artisanat", subcategory: "Tradition", image: "https://images.unsplash.com/photo-1549646849-0fa4b11f71df", rating: 5.0, desc: "Synchronisation en cours...", origin: "Tunisie" }
    ];
  }
  
  get categories() { return Array.from(new Set(this.products.map(p => p.category))); }
  
  get filteredProducts() {
    let result = this.products;

    // Filter by Category
    if (this.activeCategory !== 'Tout') {
      result = result.filter(p => p.category === this.activeCategory);
    }

    // Filter by Search Term
    if (this.searchTerm.trim()) {
      const term = this.searchTerm.toLowerCase().trim();
      result = result.filter(p => 
        p.name.toLowerCase().includes(term) || 
        (p.desc && p.desc.toLowerCase().includes(term)) ||
        (p.subcategory && p.subcategory.toLowerCase().includes(term))
      );
    }

    return result;
  }

  get totalPages() {
    return Math.ceil(this.filteredProducts.length / this.pageSize);
  }

  get paginatedProducts() {
    const start = (this.currentPage - 1) * this.pageSize;
    const end = start + this.pageSize;
    return this.filteredProducts.slice(start, end);
  }

  get displayCategories() {
    return Array.from(new Set(this.paginatedProducts.map(p => p.category)));
  }

  getSubcategories(cat: string) {
    const filtered = this.paginatedProducts.filter(p => p.category === cat);
    return Array.from(new Set(filtered.map(p => p.subcategory || 'Divers')));
  }

  getProducts(cat: string, sub: string) {
    return this.paginatedProducts.filter(p => p.category === cat && (p.subcategory || 'Divers') === sub);
  }

  setCategory(cat: string) { 
    this.activeCategory = cat; 
    this.currentPage = 1; // Reset pagination
  }

  onSearchChange() {
    this.currentPage = 1; // Reset pagination when search changes
  }
  
  goToPage(page: number) {
    if (page >= 1 && page <= this.totalPages) {
      this.currentPage = page;
      window.scrollTo({ top: 0, behavior: 'smooth' });
    }
  }

  get pageNumbers() {
    return Array.from({ length: this.totalPages }, (_, i) => i + 1);
  }

  addToCart(product: any) { this.cartService.addToCart(product); }
  openModal(product: any) { this.selectedProduct = product; document.body.style.overflow = 'hidden'; }
  closeModal() { this.selectedProduct = null; document.body.style.overflow = 'auto'; }
}
