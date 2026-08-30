from flask import Blueprint, render_template, session, request
from app.models.supabase_client import supabase
from app.utils import login_requerido
from datetime import datetime, timedelta

main_bp = Blueprint('main', __name__)

@main_bp.route('/')
@login_requerido
def home():
    usuario_id = session['usuario_id']

    negocio = supabase.table('negocios').select('*').eq('propietario_id', usuario_id).single().execute()
    negocio_data = negocio.data
    negocio_id = negocio_data['id']
    umbral = negocio_data['umbral_stock_bajo']

    productos = supabase.table('productos').select('*').eq('negocio_id', negocio_id).eq('activo', True).execute()
    lista_productos = productos.data

    total_productos = len(lista_productos)
    valor_inventario = sum(p['costo'] * p['cantidad'] for p in lista_productos)
    productos_stock_bajo = [p for p in lista_productos if p['cantidad'] <= umbral]

    
    fecha_desde_str = request.args.get('desde')
    fecha_hasta_str = request.args.get('hasta')

    if fecha_desde_str and fecha_hasta_str:
        fecha_inicio = datetime.strptime(fecha_desde_str, '%Y-%m-%d')
        fecha_fin = datetime.strptime(fecha_hasta_str, '%Y-%m-%d')
    else:
        fecha_fin = datetime.now()
        fecha_inicio = fecha_fin - timedelta(days=6)

    movimientos = supabase.table('movimientos').select('*').eq('negocio_id', negocio_id).eq('tipo', 'salida').gte('created_at', fecha_inicio.isoformat()).lte('created_at', (fecha_fin + timedelta(days=1)).isoformat()).execute()

    
    ventas_por_dia = {}
    dias_en_rango = (fecha_fin - fecha_inicio).days
    for i in range(dias_en_rango + 1):
        fecha = (fecha_inicio + timedelta(days=i)).strftime('%Y-%m-%d')
        ventas_por_dia[fecha] = 0

    for mov in movimientos.data:
        fecha_mov = mov['created_at'][:10]
        if fecha_mov in ventas_por_dia:
            ventas_por_dia[fecha_mov] += mov['cantidad']

    etiquetas_grafica = list(ventas_por_dia.keys())
    valores_grafica = list(ventas_por_dia.values())

    # --- Top 5 productos más vendidos (últimos 30 días, independiente del filtro de la gráfica) ---
    hace_30_dias = (datetime.now() - timedelta(days=30)).isoformat()

    ventas_recientes = supabase.table('movimientos') \
        .select('cantidad, productos(nombre)') \
        .eq('negocio_id', negocio_id) \
        .eq('tipo', 'salida') \
        .gte('created_at', hace_30_dias) \
        .execute()

    conteo_por_producto = {}
    for mov in ventas_recientes.data:
        nombre = mov['productos']['nombre'] if mov.get('productos') else 'Producto eliminado'
        conteo_por_producto[nombre] = conteo_por_producto.get(nombre, 0) + mov['cantidad']

    top_vendidos = sorted(conteo_por_producto.items(), key=lambda x: x[1], reverse=True)[:5]

    return render_template(
        'home.html',
        negocio=negocio_data,
        total_productos=total_productos,
        valor_inventario=valor_inventario,
        productos_stock_bajo=productos_stock_bajo,
        etiquetas_grafica=etiquetas_grafica,
        valores_grafica=valores_grafica,
        fecha_inicio_input=fecha_inicio.strftime('%Y-%m-%d'),
        fecha_fin_input=fecha_fin.strftime('%Y-%m-%d'),
        top_vendidos=top_vendidos
    )