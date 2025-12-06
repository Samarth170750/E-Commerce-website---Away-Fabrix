from flask import Flask, render_template, request, redirect, url_for, session,send_from_directory,jsonify
from pymongo import MongoClient
import random
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from email.mime.image import MIMEImage
from werkzeug.utils import secure_filename
import os
from datetime import date, timedelta
import hashlib
from uuid import uuid4
from bson import ObjectId
import re
import razorpay
import time
from detail import (
    EMAIL_USER,
    EMAIL_PASS,
    RAZORPAY_KEY_ID,
    RAZORPAY_KEY_SECRET,
    SECRET_KEY
)



app = Flask(__name__)
client = MongoClient("mongodb://localhost:27017/")
app.secret_key = SECRET_KEY
user_db = client['User']
owner_db = client['Owner']
product_db=client['Product']
RAZORPAY_KEY_ID = RAZORPAY_KEY_ID  # Replace with Razorpay Test Key ID
RAZORPAY_KEY_SECRET = RAZORPAY_KEY_SECRET  # Replace with Razorpay Test Key Secret

# Initialize Razorpay client
client = razorpay.Client(auth=(RAZORPAY_KEY_ID, RAZORPAY_KEY_SECRET))

UserId=user_db['Id']
OwnerId=owner_db['ID']
ProductId=product_db['Id']
Order=user_db['Order']
HomeImage=owner_db['Home_Images']
app.config['ALLOWED_EXTENSIONS'] = {'png', 'jpg', 'jpeg', 'gif','webp'}
UPLOAD_FOLDER = 'uploads'
app.config['UPLOAD_FOLDER'] = 'static/uploads/'

def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in app.config['ALLOWED_EXTENSIONS']


def send_email(to_email, body):
     from_email = EMAIL_USER
     from_password = EMAIL_PASS
    
     msg = MIMEMultipart()
     msg['From'] = from_email
     msg['To'] = to_email
     msg['Subject'] = 'OTP'
     msg.attach(MIMEText(body, 'plain'))
    
     try:
         server = smtplib.SMTP('smtp.gmail.com', 587)
         server.starttls()  
         server.login(from_email, from_password)
         server.sendmail(from_email, to_email, msg.as_string())
         server.quit()
         print("Email sent successfully")
     except smtplib.SMTPAuthenticationError as auth_error:
         print(f"SMTP Authentication Error: {auth_error}")
     except Exception as e:
         print(f"Failed to send email: {str(e)}")


def ssend_email(to_email, body, products):
    from_email = EMAIL_USER
    from_password = EMAIL_PASS

    msg = MIMEMultipart('related')
    msg['From'] = from_email
    msg['To'] = to_email
    msg['Subject'] = 'Product Details'

    # Attach the email body (HTML content)
    msg.attach(MIMEText(body, 'html'))

    # Attach the product images inline
    for product in products:
        # Make sure the image path is correct
        product_image_path = os.path.join('static', product['image'])  # Assuming images are in the static folder

        try:
            with open(product_image_path, 'rb') as img_file:
                img = MIMEImage(img_file.read())
                img.add_header('Content-ID', f'<{product["image"]}>')  # Assign a unique ID to the image
                msg.attach(img)
        except Exception as e:
            print(f"Error attaching image {product['image']}: {e}")

    try:
        # Set up the SMTP server and send the email
        server = smtplib.SMTP('smtp.gmail.com', 587)
        server.starttls()
        server.login(from_email, from_password)
        server.sendmail(from_email, to_email, msg.as_string())
        server.quit()
        print("Email sent successfully")
    except smtplib.SMTPAuthenticationError as auth_error:
        print(f"SMTP Authentication Error: {auth_error}")
    except Exception as e:
        print(f"Failed to send email: {str(e)}")

def hash_password(password):
    return hashlib.sha256(password.encode('utf-8')).hexdigest()

def check_password(password, hashed):
    return hash_password(password) == hashed

# return redirect(url_for('message',body_message=f"{business} business is already there",path="/main"))
# return redirect(url_for('Error',body_message=f"{business} business is already there",path="/main"))


@app.route('/Error')
def Error():
    body_message = request.args.get('body_message')
    path = request.args.get('path')
    return render_template('error.html', body_message=body_message, path=path)

@app.route('/message2')
def message2():
    body_message = request.args.get('body_message')
    return render_template('message copy.html', body_message=body_message)

@app.route('/message')
def message():
    body_message = request.args.get('body_message')
    path = request.args.get('path')
    return render_template('message.html', body_message=body_message, path=path)


@app.route('/', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        email = request.form.get('email').strip()
        password_u = request.form.get('password').strip()
        Owner = OwnerId.find_one({'email': email})
        session['user_type'] = ''  # Store user type in session

        if Owner and check_password(password_u, Owner['password']):
            session['user_type'] = 'Owner'
            return redirect(url_for('Product_List'))
        else:
            session['email'] = email
            user = UserId.find_one({'email': email})
            if user and check_password(password_u, user['password']):
                session['cart'] = None
                return redirect(url_for('home'))
            else:
                return redirect(url_for('Error', body_message="Email Id or Password was invalid", path="/"))
    return render_template('login.html', message=None)

@app.route('/verify_email', methods=['GET', 'POST'])
def verify_email():
    if request.method == 'POST':
        email = request.form.get('email').strip()
        user = UserId.find_one({'email': email})
        if user:
            session['email'] = email
            session['otp'] = random.randint(100000, 999999)
            body = f"Use this OTP to change your AWAY FABRIX account's password {session['otp']} ."
            send_email(email, body)
            return redirect(url_for('OTP'))
        else:
            return redirect(url_for('Error', body_message=f"There is no Email ID like {email}", path="/verify_email"))
    return render_template('verify email.html')

@app.route('/OTP', methods=['GET', 'POST'])
def OTP():
    if request.method == 'POST':
        otp = session.get('otp')
        entered_otp = request.form.get('otp')

        if entered_otp and entered_otp.isdigit():
            if otp and int(entered_otp) == otp:
                return redirect(url_for('Change_password'))
            else:
                return redirect(url_for('Error', body_message="Your OTP does not match", path="/verify_email"))
        else:
            return redirect(url_for('Error', body_message="Invalid OTP entered", path="/verify_email"))
    return render_template('OTPP.html')

@app.route('/Change_password', methods=['GET', 'POST'])
def Change_password():
    if request.method == 'POST':
        password = request.form.get('password')
        email = session.get('email')
        hashed_password = hash_password(password)
        UserId.update_one(
            {"email": email},
            {"$set": {"password": hashed_password}}
        )
        return redirect(url_for('message', body_message="Your password has been changed", path="/"))
    return render_template('change_password.html')

@app.route('/signup', methods=['GET', 'POST'])
def signup():
    if request.method == 'POST':
        email = request.form.get('email')
        user = UserId.find_one({'email': email})
        if not user:
            session['email'] = email
            password = request.form.get('password')
            session['password'] = hash_password(password)
            session['otp'] = random.randint(100000, 999999)

            body = f"Welcome to Away Fabrix. Your OTP is {session['otp']} ."
            send_email(email, body)
            return redirect(url_for('otp'))
        else:
            return redirect(url_for('Error', body_message="This email ID is already in use", path="/signup"))
    return render_template('signup.html')

@app.route('/otp', methods=['GET', 'POST'])
def otp():
    if request.method == 'POST':
        email = session.get('email')
        password = session.get('password')
        otp = session.get('otp')
        entered_otp = request.form.get('otp')

        if otp:
            if entered_otp and entered_otp.isdigit() and int(entered_otp) == otp:
                user_data = {
                    'email': email,
                    'password': password
                }
                UserId.insert_one(user_data)
                session.pop('otp', None)
                return redirect(url_for('message', body_message=f"{email} has been signed up successfully", path="/"))
            else:
                return redirect(url_for('Error', body_message="Your OTP does not match", path="/signup"))

        elif otp == '':
            return redirect(url_for('Error', body_message="OTP is missing or expired", path="/signup"))

        elif not entered_otp or not entered_otp.isdigit():
            return redirect(url_for('Error', body_message="Invalid OTP entered", path="/signup"))

    return render_template('otp.html', message="")



@app.route('/Product_List')
def Product_List():
    if 'user_type' in session and session['user_type'] == 'Owner':
        products = list(ProductId.aggregate([
            {"$sample": {"size": 15}},  # Randomly select 15 products
            {"$project": {"_id": 1, "name": 1, "images": 1}}  # Fetch specific fields
        ]))
        result = ProductId.aggregate([
            {
                "$group": {
                    "_id": None,  # Group all documents together
                    "unique_names": {"$addToSet": "$name"}
                }
            }
        ])
        len(products)
        result_data = list(result)
        # Check if result_data is not empty
        unique_names = []
        if result_data:
            unique_names = result_data[0].get("unique_names", [])
        print("uniquename",unique_names)
        return render_template('Product_List.html', products=products,unique_names=unique_names)
    else:
        return redirect(url_for('login'))
    
@app.route('/search_Product_List', methods=['GET'])
def search_product_list():
    if 'user_type' in session and session['user_type'] == 'Owner':
        product_name = request.args.get('product_name', '')
        if product_name:
        # Fetch products matching the search query
            results = list(ProductId.find({"name": {"$regex": product_name, "$options": "i"}}, {'_id': 1, 'name': 1, 'images': 1}))
            print("Search results:", results)

            result = ProductId.aggregate([
                {
                    "$group": {
                        "_id": None,  # Group all documents together
                        "unique_names": {"$addToSet": "$name"}
                    }
                }
            ])
            
            result_data = list(result)
            # Check if result_data is not empty
            unique_names = []
            if result_data:
                unique_names = result_data[0].get("unique_names", [])
            
            # Render the same Product_List page with filtered results
            return render_template('Product_List.html', products=results,unique_names=unique_names)
        else :
            return redirect(url_for('Product_List'))
    else:
        return redirect(url_for('login'))
    

@app.route('/delete_product', methods=['POST'])
def delete_product():
    if 'user_type' in session and session['user_type'] == 'Owner':
        product_id = request.form.get('id')
        try:
            # Convert product_id to ObjectId
            product = ProductId.find_one({"_id": ObjectId(product_id)})

            if product:
                # Get the image path
                image_path = product.get('images', 'No image found')

                # Delete the product
                ProductId.delete_one({'_id': ObjectId(product_id)})

                # Delete the associated image file
                image_full_path = "static/" + image_path
                if os.path.exists(image_full_path):
                    os.remove(image_full_path)
        except Exception as e:
            print(f"Error: {e}")
        return redirect(url_for('message',body_message=f"{product} has been deleted",path="/Product_List"))    

    else:
        return redirect(url_for('login'))
    
@app.route('/view_product', methods=["POST","GET"])
def view_product():
    if 'user_type' in session and session['user_type'] == 'Owner':
        product_id = request.args.get('view_id')  
        product = ProductId.find_one({"_id": ObjectId(product_id)})

        return render_template('view_product.html', product=product)
    else:
        return redirect(url_for('login'))

    
@app.route('/edit_product', methods=["POST","GET"])
def edit_product():
    if 'user_type' in session and session['user_type'] == 'Owner':
        product_id = request.args.get('edit_id')  
        product = ProductId.find_one({"_id": ObjectId(product_id)})
    
        if request.method == 'POST':
            product_id = request.form.get('edit_id')
            product = ProductId.find_one({"_id": ObjectId(product_id)})

            image_path = product.get('images', 'No image found')
            image_full_path = "static/" + image_path

            if os.path.exists(image_full_path):
                 os.remove(image_full_path)            


            name = request.form.get('name')
            selling_price = float(request.form.get('selling_price', 0))
            original_price = float(request.form.get('original_price', 0))
            discount_price = float(request.form.get('discount_price', 0))
            category = request.form.get('category')
            subcategory = request.form.get('subcategory')
            description = request.form.get('description')

            # Get single color
            color = request.form.get('color')

            # Get dynamic form data
            sizes = request.form.getlist('sizes[]')
            product_keywords = request.form.getlist('product_keywords[]')

            # Handle image upload
            image_urls = []  # List to store the paths of all uploaded images
            image = request.files.get('image')  # Get the uploaded file

            # Debugging: Check uploaded files
            
            # Ensure the upload folder exists
            if not os.path.exists(app.config['UPLOAD_FOLDER']):
                os.makedirs(app.config['UPLOAD_FOLDER'])

            if image and allowed_file(image.filename):  # Check if file is valid
                try:
                    # Generate a unique filename
                    filename = f"{uuid4().hex}_{secure_filename(image.filename)}"
                    image_path = os.path.join(app.config['UPLOAD_FOLDER'], filename)

                    # Save the file
                    image.save(image_path)

                    # Convert the path to store in MongoDB without the 'static/' part
                    relative_path = f"uploads/{filename}"  # Store only relative path
                    image_urls.append(relative_path)

                except Exception as e:
                    return "Error saving file"

            # Prepare product data for MongoDB
            update_data = {
                "name": name,
                "selling_price": selling_price,
                "original_price": original_price,
                "discount_price": discount_price,
                "category": category,
                "subcategory": subcategory,
                "colors": color,
                "sizes": sizes,
                "keywords": product_keywords,
                "description": description,
                "images": image_urls[0]  # Single image path
            }

            ProductId.update_one({"_id": ObjectId(product_id)}, {"$set": update_data})

            return redirect(url_for('message',body_message=f"{name} has been edited",path="/Product_List"))    
        else:
            return render_template('edit_product.html', product=product,product_id=product_id)

    else:
        return redirect(url_for('login'))
   
@app.route('/Order_Status', methods=['GET', 'POST'])
def Order_Status():
    if 'user_type' in session and session['user_type'] == 'Owner':
        if request.method == 'POST':
            search = request.form.get('search')
            print("Search query:", search)
            try:
                # Query to fetch the product matching the order_id
                document = Order.find_one(
                    {"product.order_id": search},  # Filter by order_id
                    {"_id": 0, "product": {"$elemMatch": {"order_id": search}}}  # Projection for matching product
                )

                if not document or "product" not in document:
                    return render_template('Order_Status.html', order=None, error="Order not found")
                print("document",document)
                # Pass the matching product to the template
                product_details = document["product"][0]
                return render_template('Order_Status.html', order=product_details)
            except Exception as e:
                print("Error:", str(e))
                return render_template('Order_Status.html', order=None, error="An error occurred while fetching the order")

        return render_template('Order_Status.html', order=None)
    else:
        return redirect(url_for('login'))
    
@app.route('/edit_Order_status', methods=['GET', 'POST'])
def edit_Order_status():
    if 'user_type' in session and session['user_type'] == 'Owner':
        if request.method == 'POST':
            # Retrieve order_id and status from form data
            order_id = request.form.get('order_id')
            status = request.form.get('status')

            print("o", order_id, "s", status)

            # Update the order status in MongoDB
            result = Order.update_one(
                {'product.order_id': order_id},  # Find the order by order_id
                {'$set': {'product.$[elem].status': status}},  # Update the status for the matched product
                array_filters=[{'elem.order_id': order_id}]  # Array filter to target the correct product
            )


            if result.matched_count > 0:
                return redirect(url_for('message',body_message=f"{order_id} status has been updated",path="/Order_Status"))
            else:
                return redirect(url_for('Error',body_message=f"Some thing is wrong",path="/Order_Status"))

        else:    
            order_id=request.args.get('order_id')
            print(order_id)
            document = Order.find_one(
                        {"product.order_id": order_id},  # Filter by order_id
                        {"_id": 0, "product": {"$elemMatch": {"order_id": order_id}}}  # Projection for matching product
                    )

            if not document or "product" not in document:
                return render_template('Order_Status.html', order=None, error="Order not found")
            print("document",document)
                    # Pass the matching product to the template
            product_details = document["product"][0]
            return render_template('Order_Status_edit.html', product=product_details)
    else:
        return redirect(url_for('login'))
     
@app.route('/add_product', methods=['GET', 'POST'])
def add_product():
    if 'user_type' in session and session['user_type'] == 'Owner':
        if request.method == 'POST':
            # Get form data
            name = request.form.get('name')
            selling_price = float(request.form.get('selling_price', 0))
            original_price = float(request.form.get('original_price', 0))
            discount_price = float(request.form.get('discount_price', 0))
            category = request.form.get('category')
            subcategory = request.form.get('subcategory')
            description = request.form.get('description')

            # Get single color
            color = request.form.get('color')

            # Get dynamic form data
            sizes = request.form.getlist('sizes[]')
            product_keywords = request.form.getlist('product_keywords[]')

            # Handle image upload
            image_urls = []  # List to store the paths of all uploaded images
            image = request.files.get('image')  # Get the uploaded file

            # Debugging: Check uploaded files
            
            # Ensure the upload folder exists
            if not os.path.exists(app.config['UPLOAD_FOLDER']):
                os.makedirs(app.config['UPLOAD_FOLDER'])

            if image and allowed_file(image.filename):  # Check if file is valid
                try:
                    # Generate a unique filename
                    filename = f"{uuid4().hex}_{secure_filename(image.filename)}"
                    image_path = os.path.join(app.config['UPLOAD_FOLDER'], filename)

                    # Save the file
                    image.save(image_path)

                    # Convert the path to store in MongoDB without the 'static/' part
                    relative_path = f"uploads/{filename}"  # Store only relative path
                    image_urls.append(relative_path)

                except Exception as e:
                    return "Error saving file"

            # Prepare product data for MongoDB
            product_data = {
                "name": name,
                "selling_price": selling_price,
                "original_price": original_price,
                "discount_price": (discount_price*selling_price)/100,
                "category": category,
                "subcategory": subcategory,
                "colors": color,
                "sizes": sizes,
                "keywords": product_keywords,
                "description": description,
                "reviews":[],
                "images": image_urls[0]  # Single image path
            }

            # Debugging: Print the product data before inserting

            # Insert product data into MongoDB
            try:
                result = ProductId.insert_one(product_data)
            except Exception as e:
                return f"Error inserting product into MongoDB: {e}"

            # Redirect after successful form submission
            return redirect(url_for('message',body_message=f"{name} has been added",path="/Product_List"))    

        # Render add product form
        return render_template('add_product.html')
    else:
        return redirect(url_for('login'))
    

    
@app.route('/Home_image', methods=['GET', 'POST'])
def Home_image():
    if 'user_type' in session and session['user_type'] == 'Owner':
        Images = list(HomeImage.find({}, {'_id': 1, 'image': 1}))
        return render_template('Home_image.html',Images=Images)
    else:
        return redirect(url_for('login'))
    
@app.route('/add_HomeImage', methods=['GET', 'POST'])
def add_HomeImage():
    if 'user_type' in session and session['user_type'] == 'Owner':
        if request.method == 'POST':

            image_urls = []  # List to store the paths of all uploaded images
            image = request.files.get('image')  # Get the uploaded file
            print(image)
            if not os.path.exists(app.config['UPLOAD_FOLDER']):
                    os.makedirs(app.config['UPLOAD_FOLDER'])

            if image and allowed_file(image.filename):  # Check if file is valid
                try:
                        # Generate a unique filename
                        filename = f"{uuid4().hex}_{secure_filename(image.filename)}"
                        image_path = os.path.join(app.config['UPLOAD_FOLDER'], filename)

                        # Save the file
                        image.save(image_path)

                        # Convert the path to store in MongoDB without the 'static/' part
                        relative_path = f"uploads/{filename}"  # Store only relative path
                        image_urls.append(relative_path)

                except Exception as e:
                        return "Error saving file"
                
            product_data = {
                    "image": image_urls[0]  
                }
            HomeImage.insert_one(product_data)
            return redirect(url_for('message',body_message=f"Image has been added",path="/Home_image"))    

        return render_template('add_Home_image.html')
    else:
        return redirect(url_for('login'))

@app.route('/delete_image', methods=['GET', 'POST'])
def delete_image():
    if 'user_type' in session and session['user_type'] == 'Owner':
        product_id = request.form.get('id')
        try:
            # Convert product_id to ObjectId
            product = HomeImage.find_one({"_id": ObjectId(product_id)})

            if product:
                image_path = product.get('image', 'No image found')

                HomeImage.delete_one({'_id': ObjectId(product_id)})

                # Delete the associated image file
                image_full_path = "static/" + image_path
                if os.path.exists(image_full_path):
                    os.remove(image_full_path)
        except Exception as e:
            print(f"Error: {e}")
        return redirect(url_for('message',body_message=f"Image has been deleted",path="/Home_image")) 
    else:
        return redirect(url_for('login')) 


@app.route('/home')
def home():
    session['user_type'] = ''
    product="hello"
    # Fetch men's products
    men_products = list(ProductId.aggregate([
        {"$match": {"category": "Men"}},  # Filter only Men products
        {"$sample": {"size": 15}},        # Randomly select 15 products
        {"$project": {"_id": 1, "name": 1, "images": 1, "selling_price": 1}}  # Fetch specific fields
    ]))
    
    # Fetch women's products
    women_products = list(ProductId.aggregate([
        {"$match": {"category": "Women"}},  # Filter only Women products
        {"$sample": {"size": 15}},           # Randomly select 15 products
        {"$project": {"_id": 1, "name": 1, "images": 1, "selling_price": 1}}  # Fetch specific fields
    ]))
    
    # Get unique product names and keywords
    result = ProductId.aggregate([
        {
            "$group": {
                "_id": None,  # Group all documents together
                "unique_names": {"$addToSet": "$name"},  
                "unique_keywords": {"$addToSet": {"$reduce": {  # Flatten keyword lists and remove duplicates
                    "input": "$keywords", 
                    "initialValue": [], 
                    "in": {"$setUnion": ["$$value", ["$$this"]]}}}
                }
            }
        }
    ])
    
    result_data = list(result)
    
    # Check if result_data is not empty
    unique_names = []
    unique_keywords = []
    
    if result_data:
        unique_names = result_data[0].get("unique_names", [])
        unique_keywords = result_data[0].get("unique_keywords", [])

    # Flatten the keywords list
    flattened_keywords = [item for sublist in unique_keywords for item in sublist]

    # Get unique keywords
    unique_keywords_set = list(set(flattened_keywords))

    Images = list(HomeImage.find({}, {'_id': 1, 'image': 1}))
    print("Image",Images)

    return render_template('home.html',product=product, men_products=men_products, women_products=women_products, unique_names=unique_names, unique_keywords=unique_keywords_set,Images=Images)

    

@app.route('/product_search', methods=['GET'])
def product_search():
    search_query = request.args.get('searched', '')
    page = int(request.args.get('page', 1))  # Get page number (defaults to 1)
    per_page = 20  # Number of products per page

    if search_query:
        # Search query logic with consistent sorting
        search_result = ProductId.find({
            "$or": [
                {"name": {"$regex": search_query, "$options": "i"}},
                {"keywords": {"$regex": search_query, "$options": "i"}}
            ]
        }).sort("_id", 1).skip((page - 1) * per_page).limit(per_page)

        # Aggregation for unique names and keywords
        result = ProductId.aggregate([
            {
                "$group": {
                    "_id": None,
                    "unique_names": {"$addToSet": "$name"},
                    "unique_keywords": {"$addToSet": {
                        "$reduce": {
                            "input": "$keywords",
                            "initialValue": [],
                            "in": {"$setUnion": ["$$value", ["$$this"]]}
                        }
                    }}
                }
            }
        ])

        result_data = list(result)
        unique_names, unique_keywords = [], []

        if result_data:
            unique_names = result_data[0].get("unique_names", [])
            unique_keywords = result_data[0].get("unique_keywords", [])

        # Flatten unique_keywords list
        flattened_keywords = [item for sublist in unique_keywords for item in sublist]
        unique_keywords = list(set(flattened_keywords))

        products = list(search_result)
        has_more = len(products) == per_page

        # AJAX request handling
        if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
            return jsonify({
                'products': [{'_id': str(p['_id']), 'name': p['name'], 'category': p.get('category', ''),
                              'subcategory': p.get('subcategory', ''), 'selling_price': p.get('selling_price', ''),
                              'images': p.get('images', '')} for p in products],
                'has_more': has_more
            })

        return render_template('search_results.html', 
                               products=products, 
                               search_query=search_query,
                               unique_names=unique_names,
                               unique_keywords=unique_keywords)
    else:
        return redirect(url_for('home'))



@app.route('/product', methods=['GET'])
def product():
    product_id = request.args.get('product_id')  
    product = ProductId.find_one({"_id": ObjectId(product_id)})
    product_name = product.get('name')  
    products_with_same_name = ProductId.find({"name": product_name})
    
    colors = []
    ids = []
    for p in products_with_same_name:
        colors.append(p.get('colors', []))  # Add colors from each product, if the field exists
        ids.append(p.get('_id', []))  # Add colors from each product, if the field exists
    colors.remove(product.get('colors'))  
    ids.remove(product.get('_id'))  

    formatted_description = re.sub(r'\n', '<br>', product.get('description', ''))
    for review in product.get('reviews', []):
        review['review_text'] = re.sub(r'\n', '<br>', review.get('review_text', ''))
  

    # Calculate the average rating
    ratings = [review['rate'] for review in product.get('reviews', [])]
    if ratings:
        product['average_rating'] = sum(ratings) / len(ratings)

    return render_template('product.html', product=product, colors=colors, ids=ids, formatted_description=formatted_description)

@app.route('/add_to_cart', methods=['POST'])
def add_to_cart():
    # Retrieve data from the form
    product_id = request.form.get('product_id')
    size = request.form.get('size')
    quantity = int(request.form.get('quantity'))

    # Initialize or retrieve the cart stored in the session
    cart = session.get('cart', [])  # Default to an empty list if 'cart' doesn't exist in the session
    if not cart:
        cart=[]
    # Check if the product with the same size already exists in the cart
    for item in cart:
            if item['product_id'] == product_id and item['size'] == size:
                # Update the quantity for the existing product
                item['quantity'] += quantity
                break
    else:
        # Add a new item to the cart
        cart.append({
            'product_id': product_id,
            'size': size,
            'quantity': quantity
        })
    
    # Save the updated cart back into the session
    session['cart'] = cart

    # Return a success response (or redirect to another page)
    return redirect(url_for('message2',body_message=f"product added in cart"))


@app.route('/submit_review', methods=['GET', 'POST'])
def submit_review():
    product_id = request.form.get('product_id')  # Assuming the product_id is passed in the query parameters
    review_text = request.form.get('review_text')  # Assuming the product_id is passed in the query parameters
    rating = request.form.get('rating')  # Assuming the product_id is passed in the query parameters
    review={
        "email_id":session.get('email'),
        "date":(date.today() + timedelta(days=7)).strftime('%Y-%m-%d'),
        "rate":int(rating),
        "review_text":review_text
    }
    ProductId.update_one(
            {"_id": ObjectId(product_id)},
            {"$push": {"reviews": review}}
        )
    print(review)
    return redirect(url_for('product', product_id=product_id))


@app.route('/cart')
def cart():
    # Get the cart data from the session (default to an empty list if no cart exists)

    cart = session.get('cart', [])

    # List to store the final updated cart items
    updated_cart = []

    if not cart:
        cart = []

    for item in cart:
        product_id = item.get('product_id')
        if not product_id:
            continue

        # Ensure `product_id` is converted to an ObjectId
        try:
            product_object_id = ObjectId(product_id)
        except Exception as e:
            continue

        # Query the database for product details
        product_cursor = ProductId.aggregate([
            {"$match": {"_id": product_object_id}},
            {"$project": {"name": 1, "images": 1, "selling_price": 1, "discount_price": 1}}
        ])

        for product in product_cursor:
            product['_id'] = ObjectId(product['_id'])  # Ensure `_id` is an ObjectId
            
            # Add additional fields from the cart item
            product['quantity'] = item.get('quantity', 1)
            product['size'] = item.get('size', 'N/A')

            # Append the updated product details to the updated cart
            updated_cart.append(product)
            break  # Exit after processing the first match
    return render_template('cart.html', cart=updated_cart)

@app.route('/delete_cart', methods=['POST'])
def delete_cart():
    data = request.get_json()
    product_id = data.get('product_id')
    cart = session.get('cart', [])
    index = next((i for i, item in enumerate(cart) if item['product_id'] == product_id), -1)
    cart.pop(index)  # Remove the item from the cart
    session['cart'] = cart
    return redirect(url_for('cart'))

@app.route('/place_order', methods=['POST'])
def place_order():
    # Parse JSON data sent from the frontend
    data = request.get_json()
    cart_items = data.get('cart', [])
    total=data.get('total')
    for product in cart_items:
        product_id = product['product_id']    
        mongo_product = ProductId.find_one({"_id": ObjectId(product_id)})
        if mongo_product:
            product['image'] = mongo_product.get('images')  
    session['final']=cart_items
    session['total']=total

    return jsonify({"message": "Order received successfully", "cart": cart_items})

    

@app.route('/customer_detail', methods=['GET', 'POST'])
def customer_detail():
    amount=session.get('total')
    currency = "INR"
    receipt = f"order_rcptid_{int(time.time())}"  # e.g., "order_rcptid_1671234567"
    # Create an order using Razorpay API
    order = client.order.create({
        "amount": float(amount)*100,
        "currency": currency,
        "receipt": receipt,
        "payment_capture": 1  # Auto capture payment
    })    
    email=session.get('email')
    print(float(amount))
    return render_template('customer_detail.html',amount=amount,order_id=order["id"],key=RAZORPAY_KEY_ID,email=email)

@app.route("/payment", methods=["POST"])
def payment():
    # Collect payment details from form
    payment_id = request.form.get("razorpay_payment_id")
    order_id = request.form.get("razorpay_order_id")
    signature = request.form.get("razorpay_signature")
    name = request.form.get('name')
    phone = request.form.get('phone')
    address = request.form.get('address')
    city = request.form.get('city')
    state = request.form.get('state')
    country = request.form.get('country')
    pincode = request.form.get('pincode')
    products = session.get('final')

    for order in products:
            order['order_id']=str(uuid4())
            order['status'] = 'Order Placed'
            order['Delivery_Date'] = (date.today() + timedelta(days=7)).strftime('%Y-%m-%d')

    email_body = """
        <html>
            <body>
                <h2>Product Details</h2>
                <table border="1" style="border-collapse: collapse; width: 100%;">
                    <thead>
                        <tr>
                            <th>Product image</th>
                            <th>Order Id<th>
                            <th>Quantity</th>
                            <th>Size</th>
                        </tr>
                    </thead>
                    <tbody>
        """

    for product in products:
            email_body += f"""
                <tr>
                    <td class="product-info">
                        <img src="cid:{product['image']}" alt="Product Image" style="max-width: 100px; max-height: 100px;">
                    </td>              
                    <td>{product['order_id']}</td>      
                    <td>{product['quantity']}</td>
                    <td>{product['size']}</td>
                </tr>
            """
    email_body += """
                    </tbody>
                </table>
                <br>
                <p>Name = {}</p>
                <p>Phone no. = {}</p>
                <p>Address = {}</p>
                <p>City = {}</p>
                <p>State = {}</p>
                <p>Country = {}</p>
                <p>Pincode = {}</p>
            </body>
        </html>
        """.format(name, phone, address, city, state, country, pincode)
    email=session.get('email')
    order={
            'email':email,
            'name':name,
            'phone':phone,
            'address':address,
            'city':city,
            'state':state,
            'country':country,
            'pincode':pincode,
            'product':products
    }


    # Verify payment signature
    try:
        client.utility.verify_payment_signature({
            'razorpay_order_id': order_id,
            'razorpay_payment_id': payment_id,
            'razorpay_signature': signature
        })
        Order.insert_one(order)
        recipient_email = EMAIL_USER 

        ssend_email(recipient_email, email_body, products)
        session['cart']=None 
        return redirect(url_for('message',body_message=f"Your order has been placed successfully",path="/history"))
    except razorpay.errors.SignatureVerificationError as e:
        return redirect(url_for('Error',body_message=f"Something went wrong try again",path="/cart"))


@app.route('/history', methods=['GET'])
def history():
    # Get email from the session
    email = session.get('email')  # Get email from query params
    # Query MongoDB to find documents matching the provided email
    user_data = Order.find({"email": email})
    
    result = []

    # Loop through the query result and collect all product data
    for record in user_data:
        for product in record['product']:
            result.append(product)

    # Log the product data for debugging purposes
    print("Product Data:",result)

    # Render the template with the products data
    return render_template('history.html', product=result)

@app.route('/AboutUs')
def AboutUs():
    return render_template('AboutUs.html')



if __name__ == '__main__':
    app.run(host="0.0.0.0", port=80)

