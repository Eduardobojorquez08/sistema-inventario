from flask import Blueprint, render_template, request, redirect, url_for, session, flash
from app.models.supabase_client import supabase
from datetime import timedelta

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


@auth_bp.route('/olvide-contrasena', methods=['GET', 'POST'])
def forgot_password():
    if request.method == 'POST':
        email = request.form.get('email')

        try:
            # Supabase envía automáticamente un email con un link de reset
            supabase.auth.reset_password_for_email(email)
            flash('Revisa tu email para el link de recuperación. Válido por 1 hora.')
            return redirect(url_for('auth.login'))

        except Exception as e:
            flash(f'Error: {str(e)}')
            return redirect(url_for('auth.forgot_password'))

    return render_template('auth/forgot_password.html')


@auth_bp.route('/auth/callback', methods=['GET'])
def auth_callback():
    """
    Callback que Supabase usa después de que el usuario hace clic en el link del email.
    Supabase redirige aquí con: /auth/callback?token=xxxxx&type=recovery
    """
    token = request.args.get('token')
    token_type = request.args.get('type')

    if not token or token_type != 'recovery':
        flash('Link inválido o expirado')
        return redirect(url_for('auth.login'))

    # Redirigir a la pantalla de reset password con el token
    return redirect(url_for('auth.reset_password', token=token))


@auth_bp.route('/nueva-contrasena', methods=['GET', 'POST'])
def reset_password():
    # El token viene en la URL: /nueva-contrasena?token=xxxxx
    token = request.args.get('token')

    if not token:
        flash('Link de recuperación inválido o expirado')
        return redirect(url_for('auth.login'))

    if request.method == 'POST':
        password = request.form.get('password')
        password_confirm = request.form.get('password_confirm')

        if password != password_confirm:
            flash('Las contraseñas no coinciden')
            return redirect(url_for('auth.reset_password', token=token))

        if len(password) < 6:
            flash('La contraseña debe tener al menos 6 caracteres')
            return redirect(url_for('auth.reset_password', token=token))

        try:
            # Usar el token para actualizar la contraseña
            # Primero verificar el token, luego actualizar
            user = supabase.auth.verify_otp({"token": token, "type": "recovery"})
            supabase.auth.update_user({'password': password})
            flash('Contraseña actualizada correctamente. Inicia sesión con tu nueva contraseña.')
            return redirect(url_for('auth.login'))

        except Exception as e:
            flash(f'Error al actualizar la contraseña: El link puede haber expirado. Intenta de nuevo.')
            return redirect(url_for('auth.forgot_password'))

    return render_template('auth/reset_password.html', token=token)