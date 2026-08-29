import time
from functools import wraps
from flask import session, redirect, url_for, flash
from app.models.supabase_client import supabase

def login_requerido(f):
    @wraps(f)
    def decorada(*args, **kwargs):
        if 'usuario_id' not in session:
            flash('Debes iniciar sesión para continuar')
            return redirect(url_for('auth.login'))

        try:
            expira_en = session.get('expires_at', 0)
            margen = 60  # segundos de colchón antes de que expire

            if time.time() >= expira_en - margen:
                # el token ya expiró o está por expirar: lo renovamos
                nueva_sesion = supabase.auth.refresh_session(session['refresh_token'])
                session['access_token'] = nueva_sesion.session.access_token
                session['refresh_token'] = nueva_sesion.session.refresh_token
                session['expires_at'] = nueva_sesion.session.expires_at
            else:
                # el token sigue vigente, solo lo restauramos en el cliente
                supabase.auth.set_session(session['access_token'], session['refresh_token'])

        except Exception:
            session.clear()
            flash('Tu sesión expiró, inicia sesión de nuevo')
            return redirect(url_for('auth.login'))

        return f(*args, **kwargs)
    return decorada