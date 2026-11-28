import os
from flask import Blueprint, redirect, url_for, session, flash
from authlib.integrations.flask_client import OAuth
from app.db import run_query, IntegrityError

auth_google_bp = Blueprint("auth_google", __name__, url_prefix="/auth/google")

oauth = OAuth()


def init_oauth(app):
    """Registra o provedor Google no Authlib. Chamado no create_app()."""
    oauth.init_app(app)
    oauth.register(
        name="google",
        client_id=os.getenv("GOOGLE_CLIENT_ID"),
        client_secret=os.getenv("GOOGLE_CLIENT_SECRET"),
        server_metadata_url="https://accounts.google.com/.well-known/openid-configuration",
        client_kwargs={"scope": "openid email profile"},
    )


@auth_google_bp.route("/login")
def login():
    redirect_uri = os.getenv("GOOGLE_REDIRECT_URI") or url_for(
        "auth_google.callback", _external=True
    )
    return oauth.google.authorize_redirect(redirect_uri)


@auth_google_bp.route("/callback")
def callback():
    token = oauth.google.authorize_access_token()
    userinfo = token.get("userinfo") or oauth.google.userinfo()

    google_id = userinfo["sub"]
    email = userinfo["email"].lower()
    nome = userinfo.get("name") or email.split("@")[0]
    foto_url = userinfo.get("picture")

    #verifica se ja tem conta
    conta = run_query(
        """SELECT * FROM contas
           WHERE (tipo_login='google' AND provider_id=?) OR email=?
           LIMIT 1""",
        (google_id, email),
        fetchone=True,
    )

    if conta:
        if not conta["ativo"]:
            flash("Essa conta está desativada. Reative-a em Gestão > Contas.", "danger")
            return redirect(url_for("auth_codigo.entrar"))
        conta_id = conta["id"]
        flash(f"Bem-vindo de volta, {conta['nome']}!", "success")
    else:
        # conta sem senha
        try:
            conta_id = run_query(
                """INSERT INTO contas (nome, email, senha_hash, tipo_login,
                   provider_id, foto_url)
                   VALUES (?, ?, NULL, 'google', ?, ?)""",
                (nome, email, google_id, foto_url),
                commit=True,
            )
            flash(f"Conta criada com sucesso via Google, {nome}!", "success")
        except IntegrityError:
            flash("Já existe uma conta local com esse e-mail.", "danger")
            return redirect(url_for("auth_codigo.entrar"))

    # guarda o usuário logado na sessão (mesmo formato do login por código)
    session.pop("login_pendente", None)
    session.permanent = True
    session["conta_id"] = conta_id
    return redirect(url_for("explorar.restaurantes"))


@auth_google_bp.route("/logout")
def logout():
    session.pop("conta_id", None)
    flash("Você saiu da sua conta.", "info")
    return redirect(url_for("auth_codigo.entrar"))