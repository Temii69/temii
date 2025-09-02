from flask import Flask, render_template, request, redirect, url_for, flash, session
from flask_sqlalchemy import SQLAlchemy
from flask_bootstrap import Bootstrap5
from flask_wtf import FlaskForm
from wtforms import StringField,DateTimeField,SubmitField, PasswordField
from wtforms.validators import DataRequired, Length, Email, EqualTo
from werkzeug.security import generate_password_hash, check_password_hash
from flask_login import LoginManager, UserMixin, login_required,login_user,logout_user, current_user
from flask_mail import Mail, Message
from datetime import datetime

app = Flask(__name__)

app.config ['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///students.sqlite3'
app.config['SECRET_KEY'] = 'STC2025'
app.config['MAIL_SERVER'] = 'smtp.gmail.com'
app.config['MAIL_PORT'] = 587
app.config['MAIL_TLS'] = True
app.config['MAIL_USERNAME'] = 'matthewjonas69@gmail.com'
app.config['MAIL_PASSWORD'] = 'temilola69'
app.config['MAIL_DEFAULT_SENDER'] = 'matthewjonas69@gmail.com'

db = SQLAlchemy(app)
login_manager = LoginManager(app)
login_manager.init_app(app)
# login_manager.login_view = 'Signin'
login_manager.login_message = 'Login to start using our app'
mail = Mail(app)
bootstrap = Bootstrap5(app)

class Products(db.Model):
    id = db.Column(db.Integer, primary_key=True, nullable=False)
    name = db.Column(db.String(255), nullable=False)
    price = db.Column(db.Float, nullable=False)
    desc = db.Column(db.Text, nullable=False)
    image = db.Column(db.Text, nullable=False)

    carts = db.relationship('Cart', back_populates='product')
    orders = db.relationship('Order', back_populates='product')

    def __repr__(self):
        return f'Product: {self.name}'


class Users(UserMixin, db.Model):
    id = db.Column(db.Integer, primary_key=True, nullable=False)
    username = db.Column(db.String(255), unique=True, nullable=False)
    email = db.Column(db.String(255), unique=True, nullable=False)
    password_hash = db.Column(db.String(150), nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    carts = db.relationship('Cart', back_populates='user')
    orders = db.relationship('Order', back_populates='user')

    def set_password(self, password):
        self.password_hash = generate_password_hash(password, method='scrypt', salt_length=16)

    def get_password(self, password):
        return check_password_hash(self.password_hash, password)


class Cart(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    quantity = db.Column(db.Integer, nullable=False, default=1)
    

    user_link = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    product_link = db.Column(db.Integer, db.ForeignKey('products.id'), nullable=False)

    user = db.relationship('Users', back_populates='carts')
    product = db.relationship('Products', back_populates='carts')

    def __repr__(self):
        return f'Cart: {self.id}'


class Order(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    quantity = db.Column(db.Integer, nullable=False)
    price = db.Column(db.Float, nullable=False)
    status = db.Column(db.String(100), nullable=False)
    paymnent_id = db.Column(db.String(1000), nullable=False)

    user_link = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    product_link = db.Column(db.Integer, db.ForeignKey('products.id'), nullable=False)

    user = db.relationship('Users', back_populates='orders')
    product = db.relationship('Products', back_populates='orders')

    def __repr__(self):
        return f'Order: {self.id}'


# forms
class SignUpForm(FlaskForm):
    username = StringField('Username', validators=[DataRequired(), Length(min = 8, max= 20)])
    email = StringField('Email', validators=[DataRequired(), Email()])
    password = PasswordField('Password', validators=[DataRequired(), Length(min=8)])
    password2 = PasswordField('Check Password', validators=[DataRequired(), EqualTo('password', message='Passwords must match')])
    submit = SubmitField('Sign Up')

class SignInForm(FlaskForm):
    username = StringField('Username', validators=[DataRequired()])
    password = PasswordField('Password', validators=[DataRequired()])
    submit = SubmitField('Sign In')

#views
@app.route('/')
def display():
    return render_template('display.html')


@app.route('/index')
def index():
    products = Products.query.all()
    return render_template('index.html', products = products, cart = Cart.query.filter_by(user_link = current_user.id).all())

@app.route("/products", methods = ['POST','GET'])
def create():
    if (request.method == 'POST'):
        name1 = request.form['product_name']
        desc1 = request.form['product_desc']
        image1 = request.form['product_image']
        price1 = float(request.form['product_price'])

        new_product = Products(name = name1, desc = desc1, image=image1, price=price1)
        db.session.add(new_product)
        db.session.commit()
        return redirect(url_for('index'))   
    return render_template('products.html')


@app.route('/products/<int:id>', methods = ['GET','POST'])
def update(id):
    product = Products.query.get_or_404(id)
    if (request.method == 'POST'):
        product.name = request.form['product_name']
        product.desc = request.form['product_desc']
        product.image = request.form['product_image']
        product.price = request.form['product_price']
        try:
            db.session.commit()
            return redirect(url_for('details', id=product.id))  # or wherever your product list is
        except Exception as e:
            return f"An error occurred: {e}"
    else:
        return render_template('products.html', product=product)

@app.route('/delete/<int:id>')
def delete(id):
    delete_product = Products.query.get_or_404(id)
    try:
        db.session.delete(delete_product)
        db.session.commit()
        return redirect('/')
    except Exception as e:
        return f"ERROR:(e)"
    

@app.route('/product_details/<int:id>', methods = ['GET'])
def details(id):
    product = Products.query.get_or_404(id)
    return render_template ('product_detail.html', product=product)

# @app.route('/checkout/<int:id>', methods = ['GET'])
# def checkout(id):
#     product = Products.query.get_or_404(id)
#     return render_template ('checkout.html', product= product)

@login_manager.user_loader
def load_user(userId):
    return Users.query.get(int(userId))


def welcome_email(user):
    try:
        msg = Message(
            subject="Congrats you're now a PR13XT",
            recipients=[user.email],
            sender=app.config['MAIL_DEFAULT_SENDER']
        )
        msg.body = f"""
        Dear {user.username},

        Welcome to PR13XTH00D 🚀
        """
        mail.send(msg)
        return True
    except Exception as e:
        print(f"Error sending Mail: {e}")
        return False


@app.route("/signup", methods=['GET', 'POST'])
def signup():
    form = SignUpForm()
    if form.validate_on_submit():
        # Normalize input (lowercase + strip whitespace)
        username = (form.username.data or "").strip().lower()
        email = (form.email.data or "").strip().lower()

        # Check for existing username
        if Users.query.filter_by(username=username).first():
            flash('Username is already taken.')
            return render_template('signup-form.html', form=form)

        # Check for existing email
        if Users.query.filter_by(email=email).first():
            flash('Email is already in use.')
            return render_template('signup-form.html', form=form)

        # Create and save new user
        user = Users(username=username, email=email)
        user.set_password(form.password.data)

        db.session.add(user)
        db.session.commit()

        # Send welcome email (optional function)
        if welcome_email(user):
            flash("🎉 Congratulations, you're now part of the PR13XTH00D!")
        else:
            flash('⚠️ Welcome email failed — please contact support.')

        return redirect(url_for('signin'))

    return render_template('signup-form.html', form=form)

    
@app.route('/signin', methods=['GET', 'POST'])
def signin():
    form = SignInForm()
    if form.validate_on_submit():
        username = (form.username.data or "").strip().lower()
        user = Users.query.filter_by(username=username).first()

        if user and user.get_password(form.password.data):
            login_user(user)
            flash("You've been logged in!")
            return redirect(url_for('index'))
        else:
            flash("Invalid username or password.")

    return render_template("signin-form.html", form=form)


@app.route('/logout')
@login_required
def logout():
    logout_user()
    flash('you have been logged out')
    return redirect(url_for('display'))


@app.route('/add_cart/<int:id>')
@login_required
def add_cart(id):
    product = Products.query.get_or_404(id)

    # check if item already exists in the user's cart
    cart_item = Cart.query.filter_by(user_link=current_user.id, product_link=product.id).first()

    if cart_item:
        cart_item.quantity += 1  # increase quantity if already in cart
        flash(f"Updated quantity for {product.name}")
    else:
        cart_item = Cart(user_link=current_user.id, product_link=product.id, quantity=1)
        db.session.add(cart_item)
        flash(f"Added {product.name} to cart")

    try:
        db.session.commit()
    except Exception as e:
        db.session.rollback()
        flash("Something went wrong while adding to cart")
        print("Error adding to cart:", e)

    return redirect(url_for('view_cart'))


# View cart route
@app.route("/cart")
@login_required
def view_cart():
    cart_items = Cart.query.filter_by(user_link=current_user.id).all()

    # calculate total
    total = sum(item.quantity * item.product.price for item in cart_items)

    return render_template("cart.html", cart_items=cart_items, total=total)


@app.route("/update_cart/<int:id>", methods=["POST"])
@login_required
def update_cart(id):
    item = Cart.query.get_or_404(id)

    # Ensure the cart item belongs to the logged-in user
    if item.user_link != current_user.id:
        flash("Unauthorized action.", "danger")
        return redirect(url_for("view_cart"))

    # Get new quantity from form
    new_quantity = request.form.get("quantity", type=int)

    if new_quantity is None or new_quantity < 1:
        # remove item if quantity invalid or set to 0
        db.session.delete(item)
        flash("Item removed from cart.", "info")
    else:
        item.quantity = new_quantity
        flash("Cart updated successfully.", "success")

    db.session.commit()
    return redirect(url_for("view_cart"))

@app.route("/remove_from_cart/<int:id>")
@login_required
def remove_from_cart(id):
    item = Cart.query.get_or_404(id)

    # Make sure the item belongs to the logged in user
    if item.user_link != current_user.id:
        flash("Unauthorized action.", "danger")
        return redirect(url_for("view_cart"))

    db.session.delete(item)
    db.session.commit()
    flash("Item removed from cart.", "info")
    return redirect(url_for("view_cart"))

@app.route("/checkout")
@login_required
def checkout():
    cart_items = Cart.query.filter_by(user_link=current_user.id).all()
    total = sum(item.product.price * item.quantity for item in cart_items)

    return render_template("checkout.html", cart_items=cart_items, total=total)


#run app
if __name__ == "__main__":
    with app.app_context():
        db.create_all()

        # product_data = [
        #     Products(
        #         name = "Denim pant",
        #         price = 49999.99,
        #         desc = "Denim pants, most commonly known as jeans, are trousers typically made from denim fabric, known for its twill weave and durability.",
        #         image = "https://images.samsung.com/africa_en/smartphones/galaxy-z-fold7/images/galaxy-z-fold7-features-kv.jpg?imbypass=true"
        #     ),
        #     Products(
        #         name = "tank Top",
        #         price = 15999.99,
        #         desc = "A tank top is a sleeveless shirt with shoulder straps, often made of lightweight, knitted fabric, and typically worn in warm weather.",
        #         image ="https://www.pexels.com/photo/a-group-of-people-wearing-denim-jackets-6770037/"
        #     ),
        #     Products(
        #         name = "Denim jacket",
        #         price = "49999.99",
        #         desc = "A denim jacket is a casual outerwear garment made from durable, twill-weave cotton fabric, typically blue in color.",
        #         image ="https://www.pexels.com/photo/a-group-of-people-wearing-denim-jackets-6770037/"
        #     ),
        #     Products(
        #         name = "Hoodie",
        #         price = "75999.99",
        #         desc = "A hoodie is a type of sweatshirt with an attached hood, often featuring drawstrings for adjustment.",
        #         image ="https://www.pexels.com/photo/a-group-of-people-wearing-denim-jackets-6770037/"
        #     ),
        #     Products(
        #         name = "Sweat Shirt",
        #         price = "49999.99",
        #         desc = "A sweatshirt is a long-sleeved, collarless pullover garment made of soft, absorbent fabric, often cotton.",
        #         image ="https://www.pexels.com/photo/a-group-of-people-wearing-denim-jackets-6770037/"
        #     ),
        #     Products(
        #         name = "Dungarees",
        #         price = "99999.99",
        #         desc = "Dungarees are a type of casual clothing, typically made from denim, consisting of trousers with an extra piece of cloth covering the chest and held up by straps over the shoulders.",
        #         image ="https://www.pexels.com/photo/a-group-of-people-wearing-denim-jackets-6770037/"
        #     ),
        # ]

        # Products.query.delete()
        # db.session.commit()
    app.run(debug=True, port=5001)
