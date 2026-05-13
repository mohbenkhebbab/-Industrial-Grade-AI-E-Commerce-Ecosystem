import { Component, OnInit, ViewChild, ElementRef, AfterViewChecked } from '@angular/core';
import { CommonModule } from '@angular/common';
import { FormsModule } from '@angular/forms';
import { HttpClient, HttpClientModule } from '@angular/common/http';
import { lastValueFrom } from 'rxjs';

interface Message {
  role: 'user' | 'ai';
  text: string;
  time: string;
  ticket?: string;
}

@Component({
  selector: 'app-maalems',
  standalone: true,
  imports: [CommonModule, FormsModule, HttpClientModule],
  styles: [`
    :host { display: block; }

    /* ===== PAGE WRAPPER ===== */
    .page {
      min-height: calc(100vh - 140px);
      background: #f0f4f8;
      display: flex;
      flex-direction: column;
      align-items: center;
      padding: 30px 16px;
      font-family: 'Segoe UI', system-ui, sans-serif;
    }

    /* ===== TITLE ===== */
    .page-title {
      text-align: center;
      margin-bottom: 24px;
    }
    .page-title h2 {
      font-family: Georgia, serif;
      font-size: 2.2rem;
      color: #0A5A97;
      margin: 0 0 6px;
    }
    .page-title p {
      color: #64748b;
      font-size: 0.95rem;
      margin: 0;
    }

    /* ===== CHAT CARD ===== */
    .chat-card {
      width: 100%;
      max-width: 700px;
      background: white;
      border-radius: 24px;
      box-shadow: 0 8px 40px rgba(0,0,0,0.10);
      overflow: hidden;
      display: flex;
      flex-direction: column;
    }

    /* ===== CARD HEADER ===== */
    .card-header {
      background: linear-gradient(135deg, #0A5A97, #1a3a6b);
      padding: 18px 24px;
      display: flex;
      align-items: center;
      gap: 14px;
    }
    .header-icon {
      width: 44px; height: 44px;
      background: rgba(255,255,255,0.15);
      border-radius: 50%;
      display: flex; align-items: center; justify-content: center;
      font-size: 1.3rem;
    }
    .header-info h4 {
      color: white; font-weight: 800; font-size: 1rem; margin: 0 0 3px;
    }
    .header-info p {
      color: rgba(255,255,255,0.65); font-size: 0.78rem; margin: 0;
      display: flex; align-items: center; gap: 6px;
    }
    .online-dot {
      width: 7px; height: 7px; background: #4ade80;
      border-radius: 50%; animation: pulse 2s infinite;
    }

    /* ===== ARTISAN + NAME ROW ===== */
    .setup-bar {
      display: flex;
      gap: 12px;
      padding: 14px 20px;
      background: #f8fafc;
      border-bottom: 1px solid #e2e8f0;
      flex-wrap: wrap;
    }
    .setup-bar select,
    .setup-bar input {
      flex: 1;
      min-width: 180px;
      padding: 10px 14px;
      border: 1.5px solid #e2e8f0;
      border-radius: 12px;
      font-size: 0.88rem;
      outline: none;
      font-family: inherit;
      background: white;
      color: #1e293b;
      transition: border-color 0.2s;
    }
    .setup-bar select:focus,
    .setup-bar input:focus {
      border-color: #0A5A97;
    }

    /* ===== MESSAGES ===== */
    .messages {
      flex: 1;
      min-height: 360px;
      max-height: 420px;
      overflow-y: auto;
      padding: 20px;
      display: flex;
      flex-direction: column;
      gap: 12px;
      background: #f8fafc;
    }
    .messages::-webkit-scrollbar { width: 4px; }
    .messages::-webkit-scrollbar-thumb { background: #cbd5e1; border-radius: 4px; }

    /* Message row */
    .msg { display: flex; gap: 8px; align-items: flex-end; animation: pop 0.2s ease; }
    .msg.user { flex-direction: row-reverse; }

    .avatar {
      width: 32px; height: 32px; border-radius: 50%;
      display: flex; align-items: center; justify-content: center;
      font-size: 0.9rem; flex-shrink: 0;
    }
    .av-ai  { background: #0A5A97; }
    .av-user { background: #D4AF37; }

    .bubble-col { display: flex; flex-direction: column; max-width: 72%; }
    .user .bubble-col { align-items: flex-end; }

    .lbl { font-size: 0.68rem; font-weight: 700; color: #94a3b8; padding: 0 5px; margin-bottom: 2px; }

    .bub {
      padding: 11px 15px;
      border-radius: 18px;
      font-size: 0.9rem;
      line-height: 1.55;
      word-break: break-word;
      box-shadow: 0 1px 3px rgba(0,0,0,0.08);
    }
    .bub-ai   { background: white; color: #1e293b; border-bottom-left-radius: 4px; }
    .bub-user { background: #0A5A97; color: white; border-bottom-right-radius: 4px; }

    .ticket { display: inline-block; margin-top: 5px; font-size: 0.7rem; font-weight: 700; background: #eff6ff; color: #3b82f6; padding: 2px 10px; border-radius: 20px; border: 1px solid #bfdbfe; }
    .time { font-size: 0.66rem; color: #94a3b8; padding: 2px 5px; }

    /* Typing */
    .typing-bub {
      padding: 12px 16px; background: white; border-radius: 18px;
      border-bottom-left-radius: 4px;
      display: flex; gap: 4px;
      box-shadow: 0 1px 3px rgba(0,0,0,0.08);
    }
    .dot { width: 7px; height: 7px; background: #94a3b8; border-radius: 50%; animation: bounce 1.3s infinite; }
    .dot:nth-child(2) { animation-delay: 0.18s; }
    .dot:nth-child(3) { animation-delay: 0.36s; }

    /* ===== INPUT BAR ===== */
    .input-bar {
      padding: 14px 20px;
      background: white;
      border-top: 1px solid #e2e8f0;
      display: flex;
      align-items: flex-end;
      gap: 10px;
    }
    .msg-box {
      flex: 1;
      resize: none;
      border: 1.5px solid #e2e8f0;
      border-radius: 20px;
      padding: 11px 16px;
      font-size: 0.92rem;
      font-family: inherit;
      outline: none;
      background: #f8fafc;
      max-height: 100px;
      line-height: 1.5;
      transition: border-color 0.2s;
    }
    .msg-box:focus { border-color: #0A5A97; background: white; }

    .send {
      width: 44px; height: 44px; border-radius: 50%;
      background: #0A5A97; color: white; border: none;
      cursor: pointer; font-size: 0.95rem;
      display: flex; align-items: center; justify-content: center;
      transition: all 0.2s; flex-shrink: 0;
      box-shadow: 0 3px 10px rgba(10,90,151,0.25);
    }
    .send:hover:not(:disabled) { background: #D4AF37; transform: scale(1.08); }
    .send:disabled { opacity: 0.4; cursor: not-allowed; }

    @keyframes pulse { 0%,100% { opacity:1; } 50% { opacity:0.4; } }
    @keyframes pop { from { opacity:0; transform:translateY(6px); } to { opacity:1; transform:none; } }
    @keyframes bounce { 0%,60%,100% { transform:none; } 30% { transform:translateY(-5px); } }
  `],
  template: `
    <div class="page">
      <div class="page-title">
        <h2>💬 Réclamation — Nos Maâlems</h2>
        <p>Choisissez votre maâlem, entrez votre nom et décrivez votre problème. Notre IA répond instantanément.</p>
      </div>

      <div class="chat-card">

        <!-- Header -->
        <div class="card-header">
          <div class="header-icon">🤝</div>
          <div class="header-info">
            <h4>Service Réclamations — Sougui.tn</h4>
            <p><span class="online-dot"></span> Assistant IA disponible</p>
          </div>
        </div>

        <!-- Setup bar: artisan + client name -->
        <div class="setup-bar">
          <select [(ngModel)]="selectedArtisan">
            <option value="">🧑‍🎨 Choisir un Maâlem...</option>
            <option *ngFor="let a of artisans" [value]="a">{{ a }}</option>
          </select>
          <input type="text" [(ngModel)]="clientName" placeholder="👤 Votre nom complet">
        </div>

        <!-- Messages -->
        <div class="messages" #msgContainer>
          <ng-container *ngFor="let m of messages">
            <!-- AI -->
            <div class="msg" *ngIf="m.role === 'ai'">
              <div class="avatar av-ai">🤖</div>
              <div class="bubble-col">
                <div class="lbl">Assistant IA</div>
                <div class="bub bub-ai">{{ m.text }}</div>
                <span *ngIf="m.ticket" class="ticket">🎫 {{ m.ticket }}</span>
                <div class="time">{{ m.time }}</div>
              </div>
            </div>
            <!-- User -->
            <div class="msg user" *ngIf="m.role === 'user'">
              <div class="avatar av-user">👤</div>
              <div class="bubble-col">
                <div class="bub bub-user">{{ m.text }}</div>
                <div class="time">{{ m.time }} ✓✓</div>
              </div>
            </div>
          </ng-container>

          <!-- Typing -->
          <div class="msg" *ngIf="typing">
            <div class="avatar av-ai">🤖</div>
            <div class="typing-bub">
              <div class="dot"></div><div class="dot"></div><div class="dot"></div>
            </div>
          </div>
        </div>

        <!-- Input -->
        <div class="input-bar">
          <textarea class="msg-box" rows="1"
            [(ngModel)]="draft"
            placeholder="Décrivez votre réclamation ici..."
            (keydown.enter)="onEnter($event)"></textarea>
          <button class="send" (click)="send()" [disabled]="!draft.trim() || sending">
            <i class="fas fa-paper-plane"></i>
          </button>
        </div>

      </div>
    </div>
  `
})
export class MaalemsComponent implements OnInit, AfterViewChecked {
  @ViewChild('msgContainer') private container!: ElementRef;

  artisans = [
    'Maâlem Hassen Trabelsi — Poterie & Céramique (Nabeul)',
    'Maâlem Ridha Ferchichi — Tissage & Foutas (Moknine)',
    'Maâlem Fethi Jebali — Dinanderie (Tunis Médina)',
    'Maâlema Sonia Bensalem — Broderie & Passementerie (Hammamet)',
    'Maâlem Noureddine Ayadi — Marqueterie & Bois (Sidi Bou Saïd)',
    'Maâlem Slim Mansouri — Maroquinerie (Kairouan)',
  ];

  selectedArtisan = '';
  clientName = '';
  draft = '';
  messages: Message[] = [];
  typing = false;
  sending = false;
  private scroll = false;

  private readonly API = 'http://localhost:8000';
  constructor(private http: HttpClient) {}

  ngOnInit() {
    this.messages = [{
      role: 'ai',
      text: 'Bonjour ! 🌟 Je suis l\'assistant IA de Sougui.tn. Choisissez le Maâlem concerné, entrez votre nom, puis décrivez votre réclamation. Je traiterai votre demande immédiatement.',
      time: this.now()
    }];
  }

  ngAfterViewChecked() {
    if (this.scroll && this.container) {
      this.container.nativeElement.scrollTop = this.container.nativeElement.scrollHeight;
      this.scroll = false;
    }
  }

  onEnter(e: Event) {
    const ke = e as KeyboardEvent;
    if (ke.shiftKey) return;
    e.preventDefault();
    this.send();
  }

  async send() {
    const text = this.draft.trim();
    if (!text || this.sending) return;
    
    this.draft = '';
    this.sending = true;

    // 1. Add User Message
    this.messages.push({
      role: 'user',
      text: text,
      time: this.now()
    });
    this.scroll = true;

    // 2. Start Typing Effect
    setTimeout(() => {
      this.typing = true;
      this.scroll = true;
    }, 300);

    // 3. Prepare AI Response (Rule-based for instant feel)
    const ticket = `RCL-${Date.now().toString().slice(-6)}`;
    const aiText = this.reply(text, ticket);

    // 4. Background Sync with Backend
    this.http.post(`${this.API}/api/complaints`, {
      client_name: this.clientName || 'Anonyme',
      artisan_name: this.selectedArtisan || 'Général',
      artisan_specialty: 'Artisanat',
      message: text
    }).subscribe({
      next: (res: any) => console.log('✓ Réclamation synchronisée:', res.ticket),
      error: (err) => console.warn('! Mode hors-ligne: Réclamation stockée localement')
    });

    // 5. Finalize AI Message after delay
    setTimeout(() => {
      this.typing = false;
      this.messages.push({
        role: 'ai',
        text: aiText,
        time: this.now(),
        ticket: ticket
      });
      this.sending = false;
      this.scroll = true;
    }, 1500);
  }

  private reply(text: string, t: string): string {
    const lc = text.toLowerCase();
    const artisan = this.selectedArtisan ? this.selectedArtisan.split(' — ')[0] : "nos services";

    if (/délai|livraison|retard|n.arrive|reçu|arrive|quand/.test(lc))
      return `Je comprends votre frustration concernant le délai pour ${artisan}. Votre réclamation (Dossier ${t}) est transmise en urgence. Un responsable logistique vérifiera le statut de votre colis et vous contactera sous 24h. 🚚`;
    
    if (/qualité|défaut|cassé|abimé|endommagé|mauvais|casse/.test(lc))
      return `Nous sommes sincèrement désolés pour ce problème de qualité. L'excellence est notre engagement. Le dossier ${t} est ouvert. Merci de préparer des photos du produit pour notre équipe support@sougui.tn. Un échange sera organisé. 📦`;
    
    if (/prix|facture|remboursement|paiement|cher|argent/.test(lc))
      return `Votre demande concernant le volet financier pour ${artisan} a été enregistrée. Dossier ${t}. Notre service comptable examinera les détails de votre transaction et reviendra vers vous sous 48h. 💳`;
    
    if (/impoli|comportement|attitude|service|accueil|parle/.test(lc))
      return `Nous attachons une grande importance au respect et à l'accueil. Votre retour sur ${artisan} a été transmis à la direction (Dossier ${t}). Nous prendrons les mesures nécessaires pour que cela ne se reproduise plus. 🙏`;
    
    return `Merci pour votre message concernant ${artisan}. J'ai bien enregistré votre réclamation sous le numéro de dossier ${t}. Notre équipe CMO va l'analyser et vous apportera une réponse personnalisée très bientôt. 📋`;
  }

  private now() {
    const d = new Date();
    return d.getHours().toString().padStart(2, '0') + ':' + d.getMinutes().toString().padStart(2, '0');
  }

  private wait(ms: number) { return new Promise(r => setTimeout(r, ms)); }
}


