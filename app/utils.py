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

        # Chequear si el negocio está activo
        usuario_id = session['usuario_id']
        try:
            negocio = supabase.table('negocios').select('activo').eq('propietario_id', usuario_id).single().execute()
            
            if not negocio.data.get('activo', False):
                flash('Tu suscripción ha vencido. Contacta al soporte para reactivar tu cuenta.')
                session.clear()
                return redirect(url_for('auth.login'))
        except Exception:
            # Si hay error al chequear negocio, dejar pasar (puede ser que la cuenta esté siendo creada)
            pass

        return f(*args, **kwargs)
    return decorada