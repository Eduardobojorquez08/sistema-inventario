from flask import Blueprint, render_template, request, redirect, url_for, session, flash
from app.models.supabase_client import supabase

auth_bp = Blueprint('auth', __name__)

@auth_bp.route('/registro', methods=['GET', 'POST'])
def registro():
    if request.method == 'POST':
        email = request.form.get('email')
        password = request.form.get('password')
        nombre_negocio = request.form.get('nombre_negocio')

        try:
            # Paso 1: crear la cuenta en Supabase Auth
            auth_response = supabase.auth.sign_up({
                "email": email,
                "password": password
            })
            
            usuario_id = auth_response.user.id

            # Paso 2: crear el negocio ligado a este usuario
            supabase.table('negocios').insert({
                "propietario_id": usuario_id,
                "nombre": nombre_negocio
            }).execute()

            session.permanent = True
            session['usuario_id'] = auth_response.user.id
            session['access_token'] = auth_response.session.access_token
            session['refresh_token'] = auth_response.session.refresh_token
            session['expires_at'] = auth_response.session.expires_at

            flash('¡Cuenta creada! Bienvenido a tu sistema de inventarios.')
            return redirect(url_for('main.home'))

        except Exception as e:
            flash(f'Error al registrar: {str(e)}')
            return redirect(url_for('auth.registro'))

    return render_template('auth/registro.html')

@auth_bp.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        email = request.form.get('email')
        password = request.form.get('password')

        try:
            auth_response = supabase.auth.sign_in_with_password({
                "email": email,
                "password": password
            })
            session.permanent = True
            session['usuario_id'] = auth_response.user.id
            session['access_token'] = auth_response.session.access_token
            session['refresh_token'] = auth_response.session.refresh_token
            session['expires_at'] = auth_response.session.expires_at

            return redirect(url_for('main.home'))

        except Exception as e:
            flash('Correo o contraseña incorrectos')
            return redirect(url_for('auth.login'))

    return render_template('auth/login.html')

@auth_bp.route('/logout')
def logout():
    session.clear()
    flash('Sesión cerrada correctamente')
    return redirect(url_for('auth.login'))

