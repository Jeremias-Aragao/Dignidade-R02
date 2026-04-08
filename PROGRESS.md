# Dignidade em Ação — Progresso das Implementações

## ✅ CONCLUÍDO

### 1. Pagamento via Mercado Pago
- Nova rota `/doar-online` com formulário de doação online
- Rota `/criar-preferencia-mp` (POST) cria preferência na API do MP e retorna link de checkout
- Callback routes: `/pagamento/sucesso`, `/pagamento/falha`, `/pagamento/pendente`
- Webhook `/webhook/mp` (POST) para notificações IPN/Webhook do MP
- Template `templates/doar_online.html` com botões de valor rápido (R$10/25/50/100)
- Link "💳 Pagar Online" adicionado ao menu em `base.html`
- **AÇÃO NECESSÁRIA**: Defina `MP_ACCESS_TOKEN` no `.env` ou variável de ambiente
  - Obtenha em: https://www.mercadopago.com.br/developers/panel/credentials
  - Em sandbox use `TEST-xxxx` (teste) em produção use token real

### 2. Exportação de Dados
- Rota `/admin/exportar?formato=csv&tabela=todos` (ou `voluntarios`/`doacoes`)
- Rota `/admin/exportar?formato=json&tabela=todos`
- CSV com BOM UTF-8 para compatibilidade com Excel
- Painel admin atualizado com grade de botões de exportação em 3 categorias

### 3. PWA — Instalável pelo navegador
- Rota `/manifest.json` servida dinamicamente com metadados do app
- Rota `/sw.js` com service worker (cache offline, network-first)
- Ícones PWA em `static/icons/icon-192.png` e `static/icons/icon-512.png`
- Banner de instalação no rodapé da tela (aparece quando browser suporta)
- Meta tags `apple-mobile-web-app-*` para iOS
- `display: standalone` no manifest → sem barra do navegador ao instalar

## 🔲 PENDENTE (se a conversa for interrompida, continuar daqui)

### Melhorias opcionais futuras:
- [ ] Substituir ícones placeholder por ícones reais do projeto (192x192 e 512x512 PNG)
- [ ] Configurar webhook real no painel do Mercado Pago apontando para `/webhook/mp`
- [ ] Testar fluxo completo MP em sandbox antes de ir para produção
- [ ] Adicionar notificação push via service worker (opcional)
- [ ] Exportação em Excel (.xlsx) via openpyxl (opcional - requer `pip install openpyxl`)

## Arquivos modificados/criados:
- `app.py` — rotas completas com MP + exportação + PWA
- `templates/base.html` — PWA meta tags + service worker + banner instalação
- `templates/admin.html` — seção de exportação de dados
- `templates/doar_online.html` — formulário de pagamento MP (NOVO)
- `templates/sucesso.html` — estados de pagamento MP
- `static/css/style.css` — estilos PWA banner e formulário MP
- `static/icons/icon-192.png` — ícone PWA 192x192
- `static/icons/icon-512.png` — ícone PWA 512x512
- `requirements.txt` — adicionado `mercadopago==2.3.0`
- `.env.example` — adicionado `MP_ACCESS_TOKEN`
