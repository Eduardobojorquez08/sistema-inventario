from flask import Blueprint, render_template, session
from app.models.supabase_client import supabase
from app.utils import login_requerido

main_bp = Blueprint('main', __name__)

@main_bp.route('/')
@login_requerido
def home():
    usuario_id = session['usuario_id']

    negocio = supabase.table('negocios').select('*').eq('propietario_id', usuario_id).single().execute()
    negocio_data = negocio.data
    negocio_id = negocio_data['id']
    umbral = negocio_data['umbral_stock_bajo']

    productos = supabase.table('productos').select('*').eq('negocio_id', negocio_id).execute()
    lista_productos = productos.data

    total_productos = len(lista_productos)
    valor_inventario = sum(p['costo'] * p['cantidad'] for p in lista_productos)
    productos_stock_bajo = [p for p in lista_productos if p['cantidad'] <= umbral]

    return render_template(
        'home.html',
        negocio=negocio_data,
        total_productos=total_productos,
        valor_inventario=valor_inventario,
        productos_stock_bajo=productos_stock_bajo
    )