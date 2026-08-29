from flask import Blueprint, render_template, session, request, redirect, url_for, flash
from app.models.supabase_client import supabase
from app.utils import login_requerido

proveedores_bp = Blueprint('proveedores', __name__)


@proveedores_bp.route('/proveedores')
@login_requerido
def listar():
    usuario_id = session['usuario_id']

    negocio = supabase.table('negocios').select('id').eq('propietario_id', usuario_id).single().execute()
    negocio_id = negocio.data['id']

    proveedores = supabase.table('proveedores').select('*').eq('negocio_id', negocio_id).order('nombre').execute()

    return render_template('proveedores/listar.html', proveedores=proveedores.data)


@proveedores_bp.route('/proveedores/nuevo', methods=['GET', 'POST'])
@login_requerido
def nuevo():
    usuario_id = session['usuario_id']

    negocio = supabase.table('negocios').select('id').eq('propietario_id', usuario_id).single().execute()
    negocio_id = negocio.data['id']

    if request.method == 'POST':
        nombre = request.form.get('nombre')
        telefono = request.form.get('telefono') or None
        email = request.form.get('email') or None
        nota = request.form.get('nota') or None

        try:
            supabase.table('proveedores').insert({
                "negocio_id": negocio_id,
                "nombre": nombre,
                "telefono": telefono,
                "email": email,
                "nota": nota
            }).execute()

            flash('Proveedor agregado correctamente')
            return redirect(url_for('proveedores.listar'))

        except Exception as e:
            flash(f'Error al agregar proveedor: {str(e)}')
            return redirect(url_for('proveedores.nuevo'))

    return render_template('proveedores/nuevo.html')


@proveedores_bp.route('/proveedores/editar/<proveedor_id>', methods=['GET', 'POST'])
@login_requerido
def editar(proveedor_id):
    if request.method == 'POST':
        nombre = request.form.get('nombre')
        telefono = request.form.get('telefono') or None
        email = request.form.get('email') or None
        nota = request.form.get('nota') or None

        try:
            supabase.table('proveedores').update({
                "nombre": nombre,
                "telefono": telefono,
                "email": email,
                "nota": nota
            }).eq('id', proveedor_id).execute()

            flash('Proveedor actualizado correctamente')
            return redirect(url_for('proveedores.listar'))

        except Exception as e:
            flash(f'Error al actualizar: {str(e)}')
            return redirect(url_for('proveedores.editar', proveedor_id=proveedor_id))

    proveedor = supabase.table('proveedores').select('*').eq('id', proveedor_id).single().execute()
    return render_template('proveedores/editar.html', proveedor=proveedor.data)


@proveedores_bp.route('/proveedores/eliminar/<proveedor_id>', methods=['POST'])
@login_requerido
def eliminar(proveedor_id):
    try:
        # Antes de eliminar, desvinculamos el proveedor de cualquier producto que lo tenga asignado
        supabase.table('productos').update({"proveedor_id": None}).eq('proveedor_id', proveedor_id).execute()
        supabase.table('proveedores').delete().eq('id', proveedor_id).execute()
        flash('Proveedor eliminado correctamente')
    except Exception as e:
        flash(f'Error al eliminar: {str(e)}')

    return redirect(url_for('proveedores.listar'))