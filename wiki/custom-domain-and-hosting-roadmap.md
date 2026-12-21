# Roadmap de Migración a Dominio Propio TLD y Hosting

> **Estado:** `ROADMAP (Pendiente — se ejecutará próximamente)`  
> **Motivación:** Eliminar el filtro estricto de Google AdSense sobre subdominios gratuitos (`.github.io`) y resolver el bloqueo persistente de `/sitemap.xml` (`Couldn't fetch`) en Google Search Console, manteniendo costo de hosting en **USD 0/mes**.

---

## 1. Selección de Dominio y Extensión TLD (Recomendación de Gemini Notebook)

Consulta fundamentada en el notebook [`mach-playbook-arquitectura-com`](https://notebook.google.com/notebook/77885330-843f-4314-924f-f7d95e52dc63) (`2026-12-02`):

| Prioridad | Dominio | Justificación |
| :--- | :--- | :--- |
| **#1 (Óptimo)** | **`machplaybook.com`** | Marca exacta (`MACH Playbook`), máxima confianza comercial/E-E-A-T para CTOs y Tech Leads, neutral para SEO bilingüe (116 guías ES + 34 EN). |
| **#2 (Alternativa técnica)** | **`machplaybook.dev`** | Fuerte identidad de ingeniería para `/tools/` y `/playbooks/`, aunque más enfocada a desarrolladores que a compradores enterprise. |
| **Otras alternativas** | `macharchitecture.com`, `machplaybook.io`, `composableplaybook.com` | Útiles si no estuviera disponible `.com` o si el proyecto evoluciona más allá del acrónimo MACH. |
| **Extensiones a evitar** | `.org`, `.tech` | `.org` se asocia a entidades sin fines de lucro (`machalliance.org`); `.tech` tiene menor reconocimiento y mayor historial de spam. |

---

## 2. Comparativa de Hosting y Costos

| Opción | Costo Hosting | Costo Dominio | Uso Comercial / AdSense | Compatibilidad CI/CD | Veredicto |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **GitHub Pages + Dominio Propio** | **USD 0/mes** | ~USD 10.44/año (Cloudflare Registrar) | Permitido para blogs técnicos/editorial | **100% nativo** ([`pages-deploy.yml`](file:///ubuntu-20.04/home/merolhack/fl/mach-playbook/.github/workflows/pages-deploy.yml)) | ✅ **Fase inicial recomendada** |
| **Cloudflare Pages** (build en GH Actions -> deploy `_site/`) | **USD 0/mes** | ~USD 10.44/año | **Explícitamente permitido** en plan Free | Alta (solo cambia el paso final de deploy) | ⭐ **Mejor opción a largo plazo** |
| **Vercel** | USD 0 *(Hobby)* / **USD 20/mes** *(Pro)* | ~USD 10.44/año | ❌ **Prohibido en Hobby** (monetización requiere Pro) | Media (no nativo para Ruby/Jekyll) | ❌ **Descartado** |
| **Hosting compartido (cPanel/SFTP)** | USD 3–10/mes | ~USD 10–15/año | Permitido | Baja (requiere SFTP, más lento que CDN) | ❌ **Innecesario** |

### Por qué iniciar en GitHub Pages y escalar a Cloudflare Pages si hace falta
1. **GitHub Pages + Dominio propio** mantiene exactamente el pipeline actual (Ruby 3.4 + Jekyll + 6 suites Python + HTML-Proofer), provee **HTTPS gratuito** (Let's Encrypt) y **redirección 301 automática** desde `https://mach-playbook.github.io/...` hacia `https://machplaybook.com/...` preservando todo el SEO y backlinks existentes.
2. Si tras migrar el dominio persistiera el `Couldn't fetch` en `/sitemap.xml` o se superara el límite blando de 100 GB/mes, mover el deploy final de `_site/` a **Cloudflare Pages** toma ~15 minutos, sigue costando **USD 0/mes**, ofrece ancho de banda ilimitado y control total de `_headers` y `_redirects`.

---

## 3. Checklist de Ejecución Futura

1. **Registro de dominio:** Comprar `machplaybook.com` en **Cloudflare Registrar** (precio mayorista ~USD 10.44/año) o registrador equivalente con DNS en Cloudflare.
2. **Configuración DNS:** Crear registros `A` (4 IPs de GitHub Pages) / `CNAME` (`www` -> `mach-playbook.github.io`) en Cloudflare.
3. **Repositorio (`mach-playbook`):**
   - Añadir archivo `CNAME` en la raíz con `machplaybook.com`.
   - Actualizar `url: "https://machplaybook.com"` en `_config.yml`.
   - Activar *Enforce HTTPS* en *Settings -> Pages*.
4. **Propiedades externas:**
   - Dar de alta `https://machplaybook.com` en **Google Search Console** y enviar `/sitemap.xml` + herramienta de *Cambio de dirección* desde `mach-playbook.github.io`.
   - Dar de alta `machplaybook.com` en **Google AdSense** (`ads.txt` y `<meta>` ya se heredan automáticamente).
   - Verificar flujo en **GA4** (`G-98D95S3VXX`) y **Bing Webmaster Tools / IndexNow**.
   - Actualizar `canonical_url` en futuros envíos de `scripts/publish_to_devto.py`.
5. **Plan B (opcional):** Si `/sitemap.xml` sigue bloqueado en GSC, migrar el paso `deploy` de `.github/workflows/pages-deploy.yml` a **Cloudflare Pages** (`wrangler pages deploy _site`).
