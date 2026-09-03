from flask import Flask
from datetime import timedelta
from app.routes.configuracion import configuracion_bp
from app.routes.proveedores import proveedores_bp
import os

def create_app():
    app = Flask(__name__)
    app.config['SECRET_KEY'] = os.environ.get('SECRET_KEY', 'clave-temporal-cambiar-despues')
    app.config['PERMANENT_SESSION_LIFETIME'] = timedelta(days=30)
    ...

    from app.routes.main import main_bp
    from app.routes.auth import auth_bp
    from app.routes.productos import productos_bp
    
    app.register_blueprint(main_bp)
    app.register_blueprint(auth_bp)
    app.register_blueprint(productos_bp)
    app.register_blueprint(configuracion_bp)
    app.register_blueprint(proveedores_bp)

    return app