from flask import Blueprint, render_template, session, request, redirect, url_for, flash, send_file, Response
from app.models.supabase_client import supabase
from app.utils import login_requerido
import openpyxl
from io import BytesIO
from datetime import datetime, timedelta
import barcode
from barcode.writer import SVGWriter


productos_bp = Blueprint('productos', __name__)

@productos_bp.route('/productos')
@login_requerido
def listar():
    usuario_id = session['usuario_id']

    negocio = supabase.table('negocios').select('*').eq('propietario_id', usuario_id).single().execute()
    negocio_id = negocio.data['id']

    productos = supabase.table('productos').select('*, proveedores(nombre)').eq('negocio_id', negocio_id).eq('activo', True).order('nombre').execute()

    return render_template('productos/listar.html', productos=productos.data, negocio=negocio.data)

@productos_bp.route('/productos/nuevo', methods=['GET', 'POST'])
@login_requerido
def nuevo():
    usuario_id = session['usuario_id']

    negocio = supabase.table('negocios').select('id').eq('propietario_id', usuario_id).single().execute()
    negocio_id = negocio.data['id']

    if request.method == 'POST':
        nombre = request.form.get('nombre')
        codigo_barras = request.form.get('codigo_barras') or None
        costo = request.form.get('costo') or 0
        precio = request.form.get('precio')
        cantidad = request.form.get('cantidad') or 0
        proveedor_id = request.form.get('proveedor_id') or None

        try:
            supabase.table('productos').insert({
                "negocio_id": negocio_id,
                "nombre": nombre,
                "codigo_barras": codigo_barras,
                "costo": costo,
                "precio": precio,
                "cantidad": cantidad,
                "proveedor_id": proveedor_id
            }).execute()

            flash('Producto agregado correctamente')
            return redirect(url_for('productos.listar'))

        except Exception as e:
            flash(f'Error al agregar producto: {str(e)}')
            return redirect(url_for('productos.nuevo'))

    proveedores = supabase.table('proveedores').select('*').eq('negocio_id', negocio_id).order('nombre').execute()
    return render_template('productos/nuevo.html', proveedores=proveedores.data)


@productos_bp.route('/productos/editar/<producto_id>', methods=['GET', 'POST'])
@login_requerido
def editar(producto_id):
    usuario_id = session['usuario_id']

    negocio = supabase.table('negocios').select('id').eq('propietario_id', usuario_id).single().execute()
    negocio_id = negocio.data['id']

    if request.method == 'POST':
        nombre = request.form.get('nombre')
        codigo_barras = request.form.get('codigo_barras') or None
        costo = request.form.get('costo') or 0
        precio = request.form.get('precio')
        cantidad = request.form.get('cantidad') or 0
        proveedor_id = request.form.get('proveedor_id') or None

        try:
            supabase.table('productos').update({
                "nombre": nombre,
                "codigo_barras": codigo_barras,
                "costo": costo,
                "precio": precio,
                "cantidad": cantidad,
                "proveedor_id": proveedor_id
            }).eq('id', producto_id).execute()

            flash('Producto actualizado correctamente')
            return redirect(url_for('productos.listar'))

        except Exception as e:
            flash(f'Error al actualizar: {str(e)}')
            return redirect(url_for('productos.editar', producto_id=producto_id))

    producto = supabase.table('productos').select('*').eq('id', producto_id).single().execute()
    proveedores = supabase.table('proveedores').select('*').eq('negocio_id', negocio_id).order('nombre').execute()
    return render_template('productos/editar.html', producto=producto.data, proveedores=proveedores.data)


@productos_bp.route('/productos/eliminar/<producto_id>', methods=['POST'])
@login_requerido
def eliminar(producto_id):
    try:
        supabase.table('productos').update({"activo": False}).eq('id', producto_id).execute()
        flash('Producto archivado correctamente')
    except Exception as e:
        flash(f'Error al archivar: {str(e)}')

    return redirect(url_for('productos.listar'))


@productos_bp.route('/movimientos/nuevo', methods=['GET', 'POST'])
@login_requerido
def nuevo_movimiento():
    usuario_id = session['usuario_id']

    negocio = supabase.table('negocios').select('id').eq('propietario_id', usuario_id).single().execute()
    negocio_id = negocio.data['id']

    if request.method == 'POST':
        producto_id = request.form.get('producto_id')

        if not producto_id:
            flash('Selecciona un producto válido de la lista')
            return redirect(url_for('productos.nuevo_movimiento'))

        tipo = request.form.get('tipo')
        cantidad = int(request.form.get('cantidad'))
        nota = request.form.get('nota')

        try:

            producto = supabase.table('productos').select('cantidad').eq('id', producto_id).single().execute()
            cantidad_actual = producto.data['cantidad']


            if tipo == 'entrada':
                nueva_cantidad = cantidad_actual + cantidad
            else:
                nueva_cantidad = cantidad_actual - cantidad
                if nueva_cantidad < 0:
                    flash('No hay suficiente stock para esta salida')
                    return redirect(url_for('productos.nuevo_movimiento'))


            supabase.table('movimientos').insert({
                "producto_id": producto_id,
                "negocio_id": negocio_id,
                "tipo": tipo,
                "cantidad": cantidad,
                "nota": nota
            }).execute()


            supabase.table('productos').update({
                "cantidad": nueva_cantidad
            }).eq('id', producto_id).execute()

            flash('Movimiento registrado correctamente')
            return redirect(url_for('productos.listar'))

        except Exception as e:
            flash(f'Error al registrar movimiento: {str(e)}')
            return redirect(url_for('productos.nuevo_movimiento'))

    productos = supabase.table('productos').select('*').eq('negocio_id', negocio_id).order('nombre').execute()
    return render_template('productos/nuevo_movimiento.html', productos=productos.data)

@productos_bp.route('/productos/exportar')
@login_requerido
def exportar():
    usuario_id = session['usuario_id']

    negocio = supabase.table('negocios').select('id').eq('propietario_id', usuario_id).single().execute()
    negocio_id = negocio.data['id']

    productos = supabase.table('productos').select('*, proveedores(nombre)').eq('negocio_id', negocio_id).eq('activo', True).order('nombre').execute()


    libro = openpyxl.Workbook()
    hoja = libro.active
    hoja.title = "Productos"


    hoja.append(["Nombre", "Código de barras", "Costo", "Precio", "Cantidad", "Proveedor"])


    for producto in productos.data:
        proveedor_nombre = producto['proveedores']['nombre'] if producto.get('proveedores') else '—'
        hoja.append([
            producto['nombre'],
            producto['codigo_barras'] or '—',
            producto['costo'],
            producto['precio'],
            producto['cantidad'],
            proveedor_nombre
        ])

    archivo_en_memoria = BytesIO()
    libro.save(archivo_en_memoria)
    archivo_en_memoria.seek(0)

    return send_file(
        archivo_en_memoria,
        as_attachment=True,
        download_name='productos.xlsx',
        mimetype='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet'
    )

@productos_bp.route('/movimientos/historial')
@login_requerido
def historial():
    usuario_id = session['usuario_id']

    negocio = supabase.table('negocios').select('id').eq('propietario_id', usuario_id).single().execute()
    negocio_id = negocio.data['id']

    tipo = request.args.get('tipo', 'salida')  # 'salida' = Ventas, 'entrada' = Entradas

    hoy = datetime.now().date()
    fecha_inicio_input = request.args.get('desde') or (hoy - timedelta(days=30)).isoformat()
    fecha_fin_input = request.args.get('hasta') or hoy.isoformat()

    movimientos = supabase.table('movimientos') \
        .select('*, productos(nombre)') \
        .eq('negocio_id', negocio_id) \
        .eq('tipo', tipo) \
        .gte('created_at', fecha_inicio_input) \
        .lte('created_at', fecha_fin_input + 'T23:59:59') \
        .order('created_at', desc=True) \
        .execute()

    lista = movimientos.data

    total_movimientos = len(lista)
    total_piezas = sum(m['cantidad'] for m in lista)

    conteo_por_producto = {}
    for m in lista:
        nombre = m['productos']['nombre'] if m.get('productos') else 'Producto eliminado'
        conteo_por_producto[nombre] = conteo_por_producto.get(nombre, 0) + m['cantidad']

    producto_top = max(conteo_por_producto, key=conteo_por_producto.get) if conteo_por_producto else '—'

    return render_template(
        'productos/historial.html',
        movimientos=lista,
        tipo=tipo,
        total_movimientos=total_movimientos,
        total_piezas=total_piezas,
        producto_top=producto_top,
        fecha_inicio_input=fecha_inicio_input,
        fecha_fin_input=fecha_fin_input
    )


@productos_bp.route('/productos/<producto_id>/barcode.svg')
@login_requerido
def barcode_svg(producto_id):
    producto = supabase.table('productos').select('codigo_barras').eq('id', producto_id).single().execute()
    codigo = producto.data.get('codigo_barras')

    if not codigo:
        return '', 404

    buffer = BytesIO()
    Code128 = barcode.get_barcode_class('code128')
    codigo_generado = Code128(codigo, writer=SVGWriter())
    codigo_generado.write(buffer, options={"write_text": False, "module_height": 15})
    buffer.seek(0)

    return Response(buffer.getvalue(), mimetype='image/svg+xml')


@productos_bp.route('/productos/<producto_id>/etiqueta')
@login_requerido
def etiqueta(producto_id):
    producto = supabase.table('productos').select('*').eq('id', producto_id).single().execute()

    if not producto.data.get('codigo_barras'):
        flash('Este producto no tiene código de barras. Agrégale uno desde "Editar" antes de generar la etiqueta.')
        return redirect(url_for('productos.editar', producto_id=producto_id))

    return render_template('productos/etiqueta.html', producto=producto.data)