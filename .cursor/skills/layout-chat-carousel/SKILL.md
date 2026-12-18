---
name: layout-chat-carousel
description: >-
  Implements site shell with expandable chat dock, bot FAB toggle/animations,
  and carousel UI patterns (banner hero, multi-card track, content rotator).
  Use when building or adapting Layout+chat, bot.png FAB, chat open/close
  transitions, or carousel components similar to this frontend.
---

# Layout + Chat Dock + Carousels

Reproduce only these visual/interaction patterns. Ignore unrelated page sections unless the user asks.

Reference implementation (this repo):
- Shell: `frontend/src/App.jsx`
- Chat dock + bot: `frontend/src/components/Chat/ChatDock.jsx`
- Chat UI store: `frontend/src/store/uiStore.js`
- Banner carousel: `frontend/src/components/Home/Carousel.jsx`
- Styles: `frontend/src/styles.css` (search `.layout-grid`, `.chat-dock`, `.banner-carousel`)
- Bot asset: `frontend/public/assets/bot.png`

Stack-agnostic: apply the same DOM/CSS/state contract in React, Solid, Vue, etc.

---

## 1. App shell (Layout + chat column)

### Structure

```
.app-shell
  .atmosphere          (optional decorative bg)
  .page-frame
    header             (site chrome)
    main.layout-grid   (.chat-open | .chat-closed)
      .main-column     (scrollable content)
      aside.chat-dock  (.is-open | .is-closed)
```

### Behavior contract

| State | Desktop layout | Chat dock |
|-------|----------------|-----------|
| `chatOpen = false` | 1 column (content full width) | Fixed FAB bottom-right |
| `chatOpen = true` | 2 columns: `1fr` + `--chat-w` | Dock fills right column; panel visible |

- Toggle class on `main`: `chat-open` / `chat-closed`.
- CSS variables:
  - `--chat-w: min(400px, 34vw)`
  - `--bot-fab: 112px` (desktop), `88px` (mobile)
  - `--bot-sticker: 56px` (size when chat is open)
- When chat closes, content may recenter (`max-width` + `margin-inline: auto`) with a short width transition (~0.35s).
- Mobile (`≤960px`): layout becomes single column; open chat is a fixed floating panel (`~70dvh`, bottom-right), not a second grid column. Keep FAB padding at bottom of page so content is not covered.

### State API (minimal)

```
chatOpen: boolean
unread: number
openChat()   → chatOpen=true, unread=0
closeChat()  → chatOpen=false
toggleChat()
bumpUnread() → if !chatOpen, unread++
```

Expose `onOpenChat` (and optionally `sendToChat`) so carousels/CTAs can open the dock without coupling to chat internals.

---

## 2. Bot FAB → open/close chat

### Role of `bot.png`

- Primary control to open/close the assistant.
- Not decorative-only: it is a `<button>` with `aria-label` that changes with state:
  - closed → `"Abrir asistente"`
  - open → `"Minimizar asistente"`

### Visual modes

| Mode | Class | When | Size |
|------|-------|------|------|
| FAB | `.chat-bot-toggle.is-fab` | chat closed | `--bot-fab` |
| Sticker | `.chat-bot-toggle.is-sticker` | chat open | `--bot-sticker`, absolute bottom-right inside dock |

Image rules:
- Circular crop (`border-radius: 50%`, `object-fit: cover`)
- Accent ring (`border: 3px solid` brand yellow/accent; thinner when open)
- Soft drop shadow on the button

### Dock markup (closed vs open)

```
aside.chat-dock.is-closed | .is-open
  [optional] .chat-backdrop     (mobile: tap outside to close)
  .chat-panel[.is-visible]      (chat window; visually hidden when closed)
  button.chat-bot-toggle
    img.chat-bot-img            (bot.png)
    [closed only] .chat-invite-bubble   (speech icon, pulsing)
    [closed + unread] .fab-badge
```

When closed:
- `pointer-events: none` on dock; `pointer-events: auto` on the button only.
- Position: `fixed; right/bottom ~1.25rem; z-index ≥ 25`.

When open:
- Panel becomes flex column filling the dock.
- Chat window reserves bottom padding so the sticker bot does not cover the input.

### Required animations

1. **Invite wiggle** (once after mount if chat still closed):
   - Delay ~2s, class `.is-wiggle` for ~1.6s
   - Keyframes: small rotate ±10° + translateX (origin lower-right)
   - After wiggle, if still closed and `unread < 1`, set `unread = 1` (shows badge)

2. **Invite bubble pulse** (while closed):
   - Absolute yellow circle with chat icon over the bot
   - Infinite scale 1 → 1.28 → 1 (~1.6s ease-in-out)

3. **Optional polish** (if easy): idle float 4–6px on FAB; scale/slide bot when switching fab ↔ sticker.

Do not invent complex Lottie unless requested; CSS keyframes are the default.

---

## 3. Carousels

Implement only the carousel type needed. Shared UX:

- Keyboard-friendly controls (`aria-label` on prev/next/dots)
- Autoplay with cleanup on unmount
- Manual prev/next resets or continues the timer
- Fallback UI if image fails

### A. Banner / hero carousel (primary)

Pattern: full-bleed image slides + CTA action per slide.

```
section.banner-carousel
  .banner-frame
    button.banner-hit → img.banner-img | .banner-fallback
    .banner-controls → .hero-arrow (prev) + .hero-arrow-next
  .banner-dots → button.dot[.active]
```

Data shape:

```
{ id, alt, image, ctaAction }
```

Typical `ctaAction` values:
- `open-chat` → call `onOpenChat()`
- `scroll-<sectionId>` → smooth scroll to element
- route/service id → navigate or set view

Defaults:
- Autoplay interval: **5–6s**
- Dots: inactive circle; active elongated pill in accent color
- Arrows: circular, bottom-center overlay; next uses brand green, prev uses dark ink
- Frame: rounded corners (`--radius`), `object-fit: cover`

### B. Multi-card track carousel

Pattern: horizontal track of cards (news, products).

```
.novedades-carousel
  button.hero-arrow (prev)
  .viewport → .track (translate by index) → cards
  button.hero-arrow (next)
```

- Visible count: 3 desktop / 1 mobile (matchMedia)
- Index clamped to `length - visible`
- Autoplay ~7s; loop to 0 at end

### C. Content rotator (optional)

Single panel with title/body/list/gallery; prev/next + dots; slower interval (~15–18s). Use for long-form service info, not hero banners.

---

## 4. Implementation checklist

Copy and track:

```
- [ ] layout-grid toggles chat-open / chat-closed
- [ ] ChatDock FAB uses bot.png as the only open/close control
- [ ] FAB ↔ sticker size/position on open/close
- [ ] Wiggle + pulse invite + unread badge
- [ ] Desktop split column; mobile floating panel
- [ ] onOpenChat wired from CTAs / banner slides
- [ ] Banner carousel: autoplay, arrows, dots, ctaAction
- [ ] (If needed) multi-card or rotator carousel
- [ ] a11y labels on bot button and carousel controls
```

---

## 5. Do / Don't

**Do**
- Keep chat state in one store; content only calls `openChat` / `onOpenChat`
- Reuse the same arrow/dot visual language across carousels
- Preserve bot asset aspect; never stretch non-square without `object-fit: cover` + circle mask

**Don't**
- Put the chat panel in the header or as a full-page route unless asked
- Add extra marketing sections “to match the whole site”
- Drive layout with JS measuring widths when CSS grid + classes suffice
- Auto-open chat on every page load (invite animation only)

---

## 6. When adapting to another project

1. Port CSS variables + `.layout-grid` / `.chat-dock` / `.banner-carousel` blocks first.
2. Port `ChatDock` behavior (toggle, wiggle, badge) with the local framework.
3. Wire one global `openChat`.
4. Add banner carousel with `ctaAction: "open-chat"` on at least one slide.
5. Stop unless the user requests more sections.
