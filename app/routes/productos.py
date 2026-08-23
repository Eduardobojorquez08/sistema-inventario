from flask import Blueprint, render_template, session, request, redirect, url_for, flash
from app.models.supabase_client import supabase
from app.utils import login_requerido

productos_bp = Blueprint('productos', __name__)

@productos_bp.route('/productos')
@login_requerido
def listar():
    usuario_id = session['usuario_id']

    negocio = supabase.table('negocios').select('id').eq('propietario_id', usuario_id).single().execute()
    negocio_id = negocio.data['id']

    productos = supabase.table('productos').select('*').eq('negocio_id', negocio_id).order('nombre').execute()

    return render_template('productos/listar.html', productos=productos.data)


@productos_bp.route('/productos/nuevo', methods=['GET', 'POST'])
@login_requerido
def nuevo():
    usuario_id = session['usuario_id']

    negocio = supabase.table('negocios').select('id').eq('propietario_id', usuario_id).single().execute()
    negocio_id = negocio.data['id']

    if request.method == 'POST':
        nombre = request.form.get('nombre')
        costo = request.form.get('costo') or 0
        precio = request.form.get('precio')
        cantidad = request.form.get('cantidad') or 0

        try:
            supabase.table('productos').insert({
                "negocio_id": negocio_id,
                "nombre": nombre,
                "costo": costo,
                "precio": precio,
                "cantidad": cantidad
            }).execute()

            flash('Producto agregado correctamente')
            return redirect(url_for('productos.listar'))

        except Exception as e:
            flash(f'Error al agregar producto: {str(e)}')
            return redirect(url_for('productos.nuevo'))

    return render_template('productos/nuevo.html')

@productos_bp.route('/productos/editar/<producto_id>', methods=['GET', 'POST'])
@login_requerido
def editar(producto_id):
    if request.method == 'POST':
        nombre = request.form.get('nombre')
        costo = request.form.get('costo') or 0
        precio = request.form.get('precio')
        cantidad = request.form.get('cantidad') or 0

        try:
            supabase.table('productos').update({
                "nombre": nombre,
                "costo": costo,
                "precio": precio,
                "cantidad": cantidad
            }).eq('id', producto_id).execute()

            flash('Producto actualizado correctamente')
            return redirect(url_for('productos.listar'))

        except Exception as e:
            flash(f'Error al actualizar: {str(e)}')
            return redirect(url_for('productos.editar', producto_id=producto_id))

    producto = supabase.table('productos').select('*').eq('id', producto_id).single().execute()
    return render_template('productos/editar.html', producto=producto.data)

@productos_bp.route('/productos/eliminar/<producto_id>', methods=['POST'])
@login_requerido
def eliminar(producto_id):
    try:
        supabase.table('productos').delete().eq('id', producto_id).execute()
        flash('Producto eliminado correctamente')
    except Exception as e:
        flash(f'Error al eliminar: {str(e)}')

    return redirect(url_for('productos.listar'))
