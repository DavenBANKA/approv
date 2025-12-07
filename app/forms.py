from flask_wtf import FlaskForm
from wtforms import StringField, TextAreaField, IntegerField, FloatField, SelectField, DateField, SubmitField
from wtforms.validators import DataRequired, Length, NumberRange, Email, Optional
from app.models import Category, Supplier, Product

class ProductForm(FlaskForm):
    name = StringField('Nom du produit', validators=[DataRequired(), Length(min=2, max=100)])
    description = TextAreaField('Description')
    reference = StringField('Référence', validators=[Length(max=50)])
    unit = StringField('Unité', validators=[DataRequired(), Length(max=20)])
    unit_price = FloatField('Prix unitaire', validators=[NumberRange(min=0)])
    alert_threshold = IntegerField('Seuil d\'alerte', validators=[DataRequired(), NumberRange(min=0)])
    category_id = SelectField('Catégorie', coerce=int, validators=[DataRequired()])
    supplier_id = SelectField('Fournisseur', coerce=int, validators=[DataRequired()])
    submit = SubmitField('Enregistrer')
    
    def __init__(self, *args, **kwargs):
        super(ProductForm, self).__init__(*args, **kwargs)
        self.category_id.choices = [(c.id, c.name) for c in Category.query.all()]
        self.supplier_id.choices = [(s.id, s.name) for s in Supplier.query.filter_by(is_active=True).all()]

class CategoryForm(FlaskForm):
    name = StringField('Nom de la catégorie', validators=[DataRequired(), Length(min=2, max=50)])
    description = TextAreaField('Description')
    submit = SubmitField('Enregistrer')

class SupplierForm(FlaskForm):
    name = StringField('Nom du fournisseur', validators=[DataRequired(), Length(min=2, max=100)])
    contact_person = StringField('Personne de contact', validators=[Length(max=100)])
    email = StringField('Email', validators=[Optional(), Email(), Length(max=120)])
    phone = StringField('Téléphone', validators=[Length(max=20)])
    address = TextAreaField('Adresse')
    submit = SubmitField('Enregistrer')

class StockMovementForm(FlaskForm):
    product_id = SelectField('Produit', coerce=int, validators=[DataRequired()])
    movement_type = SelectField('Type de mouvement', 
                               choices=[('IN', 'Entrée'), ('OUT', 'Sortie')],
                               validators=[DataRequired()])
    quantity = IntegerField('Quantité', validators=[DataRequired(), NumberRange(min=1)])
    unit_price = FloatField('Prix unitaire', validators=[Optional(), NumberRange(min=0)])
    reason = StringField('Motif', validators=[Length(max=100)])
    notes = TextAreaField('Notes')
    created_by = StringField('Créé par', validators=[Length(max=50)])
    submit = SubmitField('Enregistrer')
    
    def __init__(self, *args, **kwargs):
        super(StockMovementForm, self).__init__(*args, **kwargs)
        self.product_id.choices = [(p.id, f"{p.name} ({p.reference})") 
                                  for p in Product.query.filter_by(is_active=True).all()]

class PurchaseOrderForm(FlaskForm):
    supplier_id = SelectField('Fournisseur', coerce=int, validators=[DataRequired()])
    expected_delivery = DateField('Livraison prévue', validators=[Optional()])
    notes = TextAreaField('Notes')
    created_by = StringField('Créé par', validators=[Length(max=50)])
    submit = SubmitField('Créer la commande')
    
    def __init__(self, *args, **kwargs):
        super(PurchaseOrderForm, self).__init__(*args, **kwargs)
        self.supplier_id.choices = [(s.id, s.name) for s in Supplier.query.filter_by(is_active=True).all()]

class PurchaseOrderItemForm(FlaskForm):
    product_id = SelectField('Produit', coerce=int, validators=[DataRequired()])
    quantity = IntegerField('Quantité', validators=[DataRequired(), NumberRange(min=1)])
    unit_price = FloatField('Prix unitaire', validators=[DataRequired(), NumberRange(min=0)])
    submit = SubmitField('Ajouter')
    
    def __init__(self, supplier_id=None, *args, **kwargs):
        super(PurchaseOrderItemForm, self).__init__(*args, **kwargs)
        if supplier_id:
            self.product_id.choices = [(p.id, f"{p.name} ({p.reference})") 
                                      for p in Product.query.filter_by(supplier_id=supplier_id, is_active=True).all()]
        else:
            self.product_id.choices = [(p.id, f"{p.name} ({p.reference})") 
                                      for p in Product.query.filter_by(is_active=True).all()]
