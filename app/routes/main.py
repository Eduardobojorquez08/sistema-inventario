from flask import Blueprint, render_template
from app.models.supabase_client import supabase
from app.utils import login_requerido

main_bp = Blueprint('main', __name__)

@main_bp.route('/')
@login_requerido
def home():
    return render_template('home.html')