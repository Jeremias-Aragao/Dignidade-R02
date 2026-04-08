from flask import Flask, render_template, request, redirect, url_for, flash, session, jsonify, Response
import sqlite3
from pathlib import Path
from supabase import create_client
from collections import defaultdict
import uuid
import os
import io
import csv
import json

app = Flask(__name__)
ADMIN_USER = "admin"
ADMIN_PASSWORD = "proj.inter"
app.secret_key = "dignidade_em_acao_r01"

# CONFIG SUPABASE
url = "https://hdlrzoobhldhceusesux.supabase.co"
key = "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJpc3MiOiJzdXBhYmFzZSIsInJlZiI6ImhkbHJ6b29iaGxkaGNldXNlc3V4Iiwicm9sZSI6ImFub24iLCJpYXQiOjE3NzQzMDc0MDcsImV4cCI6MjA4OTg4MzQwN30.0OpKWOyBirCOWdbZR6M7CLcojlqUNgig388hYudS9UA"
supabase = create_client(url, key)

# MERCADO PAGO — substitua pelo seu Access Token real
MP_ACCESS_TOKEN = os.environ.get("MP_ACCESS_TOKEN", "SEU_ACCESS_TOKEN_AQUI")

BASE_DIR = Path(__file__).resolve().parent
INSTANCE_DIR = BASE_DIR / "instance"
DB_PATH = INSTANCE_DIR / "dignidade.db"


def get_connection():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    INSTANCE_DIR.mkdir(exist_ok=True)
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS voluntarios (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            nome TEXT NOT NULL,
            telefone TEXT NOT NULL,
            email TEXT,
            tipo_ajuda TEXT NOT NULL,
            disponibilidade TEXT NOT NULL,
            observacao TEXT,
            criado_em TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS doacoes (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            nome TEXT NOT NULL,
            contato TEXT NOT NULL,
            tipo_doacao TEXT NOT NULL,
            descricao TEXT NOT NULL,
            criado_em TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)
    conn.commit()
    conn.close()


@app.route("/")
def index():
    return render_template("index.html")


@app.route("/voluntario", methods=["GET", "POST"])
def voluntario():
    if request.method == "POST":
        nome = request.form.get("nome", "").strip()
        telefone = request.form.get("telefone", "").strip()
        email = request.form.get("email", "").strip()
        tipo_ajuda = request.form.get("tipo_ajuda", "").strip()
        disponibilidade = request.form.get("disponibilidade", "").strip()
        observacao = request.form.get("observacao", "").strip()

        if not nome or not telefone or not tipo_ajuda or not disponibilidade:
            flash("Preencha os campos obrigatórios.", "erro")
            return redirect(url_for("voluntario"))

        data = {
            "nome": nome,
            "telefone": telefone,
            "email": email,
            "tipo_ajuda": tipo_ajuda,
            "disponibilidade": disponibilidade,
            "observacao": observacao
        }
        supabase.table("voluntarios").insert(data).execute()
        return redirect(url_for("sucesso", tipo="voluntario"))

    return render_template("voluntario.html")


@app.route("/doacao", methods=["GET", "POST"])
def doacao():
    if request.method == "POST":
        nome = request.form.get("nome", "").strip()
        contato = request.form.get("contato", "").strip()
        tipo_doacao = request.form.get("tipo_doacao", "").strip()
        descricao = request.form.get("descricao", "").strip()

        if not nome or not contato or not tipo_doacao or not descricao:
            flash("Preencha os campos obrigatórios.", "erro")
            return redirect(url_for("doacao"))

        data = {
            "nome": nome,
            "contato": contato,
            "tipo_doacao": tipo_doacao,
            "descricao": descricao
        }

        if tipo_doacao == "Apoio financeiro":
            valor_str = request.form.get("valor", "").strip()
            comprovante = request.files.get("comprovante")

            if not valor_str:
                flash("Informe o valor para doações financeiras.", "erro")
                return redirect(url_for("doacao"))

            if not comprovante or comprovante.filename == "":
                flash("Envie o comprovante para doações financeiras.", "erro")
                return redirect(url_for("doacao"))

            try:
                valor = float(valor_str.replace(",", "."))
            except ValueError:
                flash("Valor inválido.", "erro")
                return redirect(url_for("doacao"))

            extensao = os.path.splitext(comprovante.filename)[1].lower()
            import time
            nome_arquivo = f"{int(time.time())}_{uuid.uuid4().hex}{extensao}"
            conteudo = comprovante.read()
            content_type = comprovante.content_type or "application/octet-stream"

            supabase.storage.from_("comprovantes").upload(
                path=nome_arquivo,
                file=conteudo,
                file_options={"content-type": content_type}
            )

            url_comprovante = (
                f"{url}/storage/v1/object/public/comprovantes/{nome_arquivo}"
            )

            data["valor"] = valor
            data["url_comprovante"] = url_comprovante

        supabase.table("doacoes").insert(data).execute()
        return redirect(url_for("sucesso", tipo="doacao"))

    return render_template("doacao.html")


# ─── MERCADO PAGO ────────────────────────────────────────────────────────────

@app.route("/doar-online", methods=["GET", "POST"])
def doar_online():
    """Página de doação financeira via Mercado Pago."""
    return render_template("doar_online.html")


@app.route("/criar-preferencia-mp", methods=["POST"])
def criar_preferencia_mp():
    """Cria preferência de pagamento no Mercado Pago e retorna o link de checkout."""
    import urllib.request
    import urllib.error

    dados = request.get_json()
    nome_doador = dados.get("nome", "Doador Anônimo")
    email_doador = dados.get("email", "doador@dignidade.org")
    valor = float(dados.get("valor", 10))

    base_url = request.host_url.rstrip("/")

    payload = {
        "items": [
            {
                "title": "Doação — Dignidade em Ação",
                "description": "Apoio financeiro ao projeto social",
                "quantity": 1,
                "currency_id": "BRL",
                "unit_price": valor
            }
        ],
        "payer": {
            "name": nome_doador,
            "email": email_doador
        },
        "back_urls": {
            "success": f"{base_url}/pagamento/sucesso",
            "failure": f"{base_url}/pagamento/falha",
            "pending": f"{base_url}/pagamento/pendente"
        },
        "auto_return": "approved",
        "statement_descriptor": "DIGNIDADE EM ACAO",
        "external_reference": str(uuid.uuid4())
    }

    req = urllib.request.Request(
        "https://api.mercadopago.com/checkout/preferences",
        data=json.dumps(payload).encode("utf-8"),
        headers={
            "Content-Type": "application/json",
            "Authorization": f"Bearer {MP_ACCESS_TOKEN}"
        },
        method="POST"
    )

    try:
        with urllib.request.urlopen(req) as resp:
            resultado = json.loads(resp.read())
            # Em produção use init_point; em sandbox use sandbox_init_point
            link = resultado.get("sandbox_init_point") or resultado.get("init_point")
            return jsonify({"link": link, "id": resultado.get("id")})
    except urllib.error.HTTPError as e:
        erro = e.read().decode()
        return jsonify({"erro": erro}), 400


@app.route("/pagamento/sucesso")
def pagamento_sucesso():
    # Salva doação financeira via MP no Supabase
    external_ref = request.args.get("external_reference", "")
    payment_id = request.args.get("payment_id", "")
    collection_status = request.args.get("collection_status", "")

    if collection_status == "approved":
        # Registra como doação aprovada (dados básicos — webhook ideal para produção)
        data = {
            "nome": "Doador MP",
            "contato": "mercadopago",
            "tipo_doacao": "Apoio financeiro",
            "descricao": f"Pagamento via Mercado Pago — ID {payment_id}",
            "valor": 0,  # valor real viria via webhook
            "url_comprovante": f"https://www.mercadopago.com.br/activities"
        }
        try:
            supabase.table("doacoes").insert(data).execute()
        except Exception:
            pass

    return render_template("sucesso.html", tipo="pagamento_mp")


@app.route("/pagamento/falha")
def pagamento_falha():
    return render_template("sucesso.html", tipo="pagamento_falha")


@app.route("/pagamento/pendente")
def pagamento_pendente():
    return render_template("sucesso.html", tipo="pagamento_pendente")


# ─── WEBHOOK MERCADO PAGO ─────────────────────────────────────────────────────

@app.route("/webhook/mp", methods=["POST"])
def webhook_mp():
    """Recebe notificações IPN/Webhook do Mercado Pago."""
    dados = request.get_json(silent=True) or {}
    topic = dados.get("type") or request.args.get("topic", "")
    resource_id = dados.get("data", {}).get("id") or request.args.get("id", "")

    if topic in ("payment", "merchant_order") and resource_id:
        import urllib.request
        req = urllib.request.Request(
            f"https://api.mercadopago.com/v1/payments/{resource_id}",
            headers={"Authorization": f"Bearer {MP_ACCESS_TOKEN}"}
        )
        try:
            with urllib.request.urlopen(req) as resp:
                pagamento = json.loads(resp.read())
                status = pagamento.get("status")
                if status == "approved":
                    valor = float(pagamento.get("transaction_amount", 0))
                    email_payer = pagamento.get("payer", {}).get("email", "")
                    nome_payer = pagamento.get("payer", {}).get("first_name", "Doador MP")
                    ext_ref = pagamento.get("external_reference", "")

                    data = {
                        "nome": nome_payer,
                        "contato": email_payer,
                        "tipo_doacao": "Apoio financeiro",
                        "descricao": f"Pagamento MP aprovado — ref {ext_ref}",
                        "valor": valor,
                        "url_comprovante": f"https://www.mercadopago.com.br/activities"
                    }
                    supabase.table("doacoes").upsert(data).execute()
        except Exception:
            pass

    return jsonify({"ok": True}), 200


# ─── EXPORTAÇÃO DE DADOS ──────────────────────────────────────────────────────

@app.route("/admin/exportar")
def exportar_dados():
    if not session.get("logado"):
        return redirect(url_for("login"))

    formato = request.args.get("formato", "csv")
    tabela = request.args.get("tabela", "todos")

    resp_vol = supabase.table("voluntarios").select("*").execute()
    resp_do = supabase.table("doacoes").select("*").execute()
    voluntarios = resp_vol.data or []
    doacoes = resp_do.data or []

    if formato == "json":
        payload = {}
        if tabela in ("voluntarios", "todos"):
            payload["voluntarios"] = voluntarios
        if tabela in ("doacoes", "todos"):
            payload["doacoes"] = doacoes
        return Response(
            json.dumps(payload, ensure_ascii=False, indent=2),
            mimetype="application/json",
            headers={"Content-Disposition": "attachment; filename=dignidade_dados.json"}
        )

    # CSV
    output = io.StringIO()
    writer = csv.writer(output)

    if tabela in ("voluntarios", "todos"):
        writer.writerow(["=== VOLUNTÁRIOS ==="])
        if voluntarios:
            writer.writerow(voluntarios[0].keys())
            for v in voluntarios:
                writer.writerow(v.values())
        writer.writerow([])

    if tabela in ("doacoes", "todos"):
        writer.writerow(["=== DOAÇÕES ==="])
        if doacoes:
            writer.writerow(doacoes[0].keys())
            for d in doacoes:
                writer.writerow(d.values())

    output.seek(0)
    return Response(
        "\ufeff" + output.getvalue(),  # BOM para Excel abrir corretamente
        mimetype="text/csv; charset=utf-8",
        headers={"Content-Disposition": "attachment; filename=dignidade_dados.csv"}
    )


# ─── ROTAS ORIGINAIS ──────────────────────────────────────────────────────────

@app.route("/sucesso")
def sucesso():
    tipo = request.args.get("tipo", "registro")
    return render_template("sucesso.html", tipo=tipo)


@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        user = request.form.get("user")
        password = request.form.get("password")
        if user == ADMIN_USER and password == ADMIN_PASSWORD:
            session["logado"] = True
            return redirect(url_for("admin"))
        else:
            flash("Login inválido")
    return render_template("login.html")


@app.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("login"))


@app.route("/admin")
def admin():
    if not session.get("logado"):
        return redirect(url_for("login"))

    response_vol = supabase.table("voluntarios").select("*").execute()
    response_do = supabase.table("doacoes").select("*").execute()

    voluntarios = response_vol.data
    doacoes = response_do.data

    total_voluntarios = len(voluntarios)
    total_doacoes = len(doacoes)

    return render_template(
        "admin.html",
        voluntarios=voluntarios,
        doacoes=doacoes,
        total_voluntarios=total_voluntarios,
        total_doacoes=total_doacoes
    )


@app.route("/admin/relatorio-financeiro")
def relatorio_financeiro():
    if not session.get("logado"):
        return redirect(url_for("login"))

    response = (
        supabase.table("doacoes")
        .select("*")
        .eq("tipo_doacao", "Apoio financeiro")
        .execute()
    )
    registros = response.data

    por_mes = defaultdict(lambda: {"quantidade": 0, "total": 0.0})
    por_ano = defaultdict(lambda: {"quantidade": 0, "total": 0.0})

    for r in registros:
        created = r.get("created_at", "")
        if not created:
            continue
        partes = created[:10].split("-")
        ano = partes[0]
        mes = partes[1]
        chave_mes = f"{mes}/{ano}"
        valor = float(r.get("valor") or 0)

        por_mes[chave_mes]["quantidade"] += 1
        por_mes[chave_mes]["total"] += valor
        por_ano[ano]["quantidade"] += 1
        por_ano[ano]["total"] += valor

    meses_ordenados = sorted(
        por_mes.items(),
        key=lambda x: (x[0][3:], x[0][:2]),
        reverse=True
    )
    anos_ordenados = sorted(por_ano.items(), key=lambda x: x[0], reverse=True)

    return render_template(
        "relatorio_financeiro.html",
        por_mes=meses_ordenados,
        por_ano=anos_ordenados
    )


@app.route("/admin/relatorio-geral")
def relatorio_geral():
    if not session.get("logado"):
        return redirect(url_for("login"))

    resp_vol = supabase.table("voluntarios").select("created_at").execute()
    resp_do = supabase.table("doacoes").select("created_at").execute()

    def agrupar(registros):
        por_mes = defaultdict(int)
        por_ano = defaultdict(int)
        for r in registros:
            created = r.get("created_at", "")
            if not created:
                continue
            partes = created[:10].split("-")
            ano = partes[0]
            mes = partes[1]
            chave_mes = f"{mes}/{ano}"
            por_mes[chave_mes] += 1
            por_ano[ano] += 1
        meses = sorted(
            por_mes.items(),
            key=lambda x: (x[0][3:], x[0][:2]),
            reverse=True
        )
        anos = sorted(por_ano.items(), key=lambda x: x[0], reverse=True)
        return meses, anos

    vol_mes, vol_ano = agrupar(resp_vol.data)
    do_mes, do_ano = agrupar(resp_do.data)

    return render_template(
        "relatorio_geral.html",
        vol_mes=vol_mes,
        vol_ano=vol_ano,
        do_mes=do_mes,
        do_ano=do_ano
    )


@app.route("/detalhes")
def detalhes():
    return render_template("detalhes.html")


# ─── PWA: manifest e service worker ─────────────────────────────────────────

@app.route("/manifest.json")
def manifest():
    manifest_data = {
        "name": "Dignidade em Ação",
        "short_name": "Dignidade",
        "description": "Plataforma de apoio às ações sociais do Instituto Pelo Bem",
        "start_url": "/",
        "display": "standalone",
        "background_color": "#f4f7f8",
        "theme_color": "#0f766e",
        "orientation": "portrait-primary",
        "icons": [
            {
                "src": "/static/icons/icon-192.png",
                "sizes": "192x192",
                "type": "image/png",
                "purpose": "any maskable"
            },
            {
                "src": "/static/icons/icon-512.png",
                "sizes": "512x512",
                "type": "image/png",
                "purpose": "any maskable"
            }
        ],
        "screenshots": [],
        "categories": ["social", "lifestyle"]
    }
    return Response(
        json.dumps(manifest_data, ensure_ascii=False),
        mimetype="application/manifest+json"
    )


@app.route("/sw.js")
def service_worker():
    sw_code = """
const CACHE_NAME = 'dignidade-v1';
const URLS_TO_CACHE = [
  '/',
  '/static/css/style.css',
  '/voluntario',
  '/doacao',
  '/detalhes',
  '/manifest.json'
];

self.addEventListener('install', event => {
  event.waitUntil(
    caches.open(CACHE_NAME).then(cache => cache.addAll(URLS_TO_CACHE))
  );
  self.skipWaiting();
});

self.addEventListener('activate', event => {
  event.waitUntil(
    caches.keys().then(keys =>
      Promise.all(keys.filter(k => k !== CACHE_NAME).map(k => caches.delete(k)))
    )
  );
  self.clients.claim();
});

self.addEventListener('fetch', event => {
  if (event.request.method !== 'GET') return;
  event.respondWith(
    fetch(event.request)
      .then(response => {
        const clone = response.clone();
        caches.open(CACHE_NAME).then(cache => cache.put(event.request, clone));
        return response;
      })
      .catch(() => caches.match(event.request))
  );
});
"""
    return Response(sw_code, mimetype="application/javascript",
                    headers={"Service-Worker-Allowed": "/"})


init_db()

if __name__ == "__main__":
    app.run(debug=True)
