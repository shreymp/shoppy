from imports import *

app = Flask(__name__)
app.config['SECRET_KEY'] = 'po09u8u2rjojasido0p330ru9j'
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///shop.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db = SQLAlchemy(app)
Bootstrap(app)
login_manager = LoginManager()
login_manager.init_app(app)


@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))


class User(UserMixin, db.Model):
    __tablename__ = 'users'
    id = Column(Integer, primary_key=True)
    name = Column(String(150), nullable=False)
    email = Column(String(150), nullable=False, unique=True)
    password = Column(String(150), nullable=False)


class Product(db.Model):
    __tablename__ = 'products'
    id = Column(Integer, primary_key=True)
    name = Column(String, nullable=False, unique=True)
    price = Column(Float, nullable=False)
    description = Column(String, nullable=False)
    picture_url = Column(String)
    status = Column(String, nullable=False)
    rating = Column(Integer, nullable=False)


def admin_only(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if current_user.id != 1:
            return abort(403)
        return f(*args, **kwargs)

    return decorated_function


shopping_cart = {}


@app.route('/')
def shoppy_home():
    products = Product.query.all()
    return render_template('index.html', products=products, current_user=current_user, cart_len=len(shopping_cart))


@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        email = request.form.get('email')
        password = request.form.get('password')

        user = User.query.filter_by(email=email).first()

        if not user:
            flash('Email not found. Please try again or sign up for an account.')
            return redirect(url_for('login'))
        elif not check_password_hash(user.password, password):
            flash('The password does not match. Try Again')
            return redirect(url_for('login'))
        else:
            login_user(user)
            if request.args.get('for_checkout'):
                return redirect(url_for('checkout'))

            return redirect(url_for('shoppy_home'))

    return render_template('login.html', current_user=current_user, cart_len=len(shopping_cart))


@app.route('/logout')
def logout():
    global shopping_cart
    logout_user()
    shopping_cart = {}
    return redirect(url_for('shoppy_home'))


@app.route('/signup', methods=["GET", "POST"])
def signup():
    if request.method == 'POST':
        password = request.form.get('password')
        cpassword = request.form.get('cpassword')

        if not password == cpassword:
            flash('The passwords do not match. Please try again.')
            return redirect(url_for('signup'))
        elif password == cpassword:
            email = request.form.get('email')
            user = User.query.filter_by(email=email).first()
            if user:
                flash('An account with this email already exists. Please try logging in.')
                return redirect(url_for('login'))
            else:
                new_user = User(name=request.form.get('name'), email=email,
                                password=generate_password_hash(password, salt_length=20))
                db.session.add(new_user)
                db.session.commit()

                login_user(new_user)

                return redirect(url_for('shoppy_home'))

    return render_template('signup.html', current_user=current_user, cart_len=len(shopping_cart))


@app.route('/about')
def about_us():
    return render_template('about.html', current_user=current_user, cart_len=len(shopping_cart))


@app.route('/cart')
def cart():
    return render_template('cart.html', cart=shopping_cart, current_user=current_user, cart_len=len(shopping_cart))


@app.route('/remove-from-cart')
def remove_from_cart():
    key = request.args.get('key')
    shopping_cart.pop(key)
    return redirect(url_for('cart'))


@app.route('/view-product', methods=['GET', "POST"])
def view_product():
    if request.method == 'POST':
        quantity = request.form.get('qty')
        product_to_add = Product.query.get(request.args.get('id'))
        shopping_cart[f'{product_to_add.name}'] = [product_to_add, quantity]
        print(shopping_cart)
        return redirect(url_for('cart'))

    id = request.args.get('id')
    product_to_view = Product.query.get(id)
    return render_template('view-product.html', product=product_to_view, current_user=current_user,
                           cart_len=len(shopping_cart))


@app.route('/add-product', methods=['GET', 'POST'])
@admin_only
def add_product():
    if request.method == 'POST':
        name = request.form.get('name')
        price = float(str(request.form.get('price')).removeprefix('$'))
        description = request.form.get('description')
        status = request.form.get('status')
        rating = request.form.get('rating')

        new_product = Product(name=name, price=price, description=description, status=status, rating=rating)
        db.session.add(new_product)
        db.session.commit()
        return redirect(url_for('shoppy_home'))

    return render_template('add-product.html', current_user=current_user)


@app.route('/edit-product', methods=['GET', 'POST'])
@admin_only
def edit_product():
    id = request.args.get('id')
    product_to_edit = Product.query.get(id)
    if request.method == 'POST':
        product_to_edit.name = request.form.get('name')
        product_to_edit.price = request.form.get('price')
        product_to_edit.description = request.form.get('description')
        product_to_edit.status = request.form.get('status')
        product_to_edit.rating = request.form.get('rating')

        db.session.commit()
        return redirect(url_for('shoppy_home'))

    return render_template('edit-product.html', product=product_to_edit, current_user=current_user)


@app.route('/delete-product', methods=['GET', 'POST'])
@admin_only
def delete_product():
    id = request.args.get('id')
    product_to_delete = Product.query.get(id)

    if request.method == 'POST':
        db.session.delete(product_to_delete)
        db.session.commit()

        return redirect(url_for('shoppy_home'))
    return render_template('delete-product.html', product=product_to_delete, current_user=current_user)


@app.route('/checkout')
@login_required
def checkout():
    if request.method == 'POST':
        ccn = request.form.get('ccn')
        exp_date = request.form.get('exp-date')
        cvc = request.form.get('cvc')

        return redirect(url_for('shoppy_home'))

    return render_template('checkout.html')



if __name__ == '__main__':
    app.run(debug=True)
