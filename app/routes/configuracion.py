from flask import Blueprint, render_template, session, request, redirect, url_for, flash
from app.models.supabase_client import supabase
from app.utils import login_requerido

configuracion_bp = Blueprint('configuracion', __name__)

@configuracion_bp.route('/configuracion', methods=['GET', 'POST'])
@login_requerido
def configuracion():
    usuario_id = session['usuario_id']

    negocio = supabase.table('negocios').select('*').eq('propietario_id', usuario_id).single().execute()
    negocio_data = negocio.data

    if request.method == 'POST':
        nombre = request.form.get('nombre')
        umbral_stock_bajo = request.form.get('umbral_stock_bajo')

        try:
            supabase.table('negocios').update({
                "nombre": nombre,
                "umbral_stock_bajo": umbral_stock_bajo
            }).eq('id', negocio_data['id']).execute()

            flash('Configuración actualizada correctamente')
            return redirect(url_for('configuracion.configuracion'))

        except Exception as e:
            flash(f'Error al actualizar: {str(e)}')
            return redirect(url_for('configuracion.configuracion'))

    return render_template('configuracion.html', negocio=negocio_data)