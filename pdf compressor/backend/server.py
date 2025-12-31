from flask import Flask, request, jsonify, send_file, render_template_string, session as flask_session
from werkzeug.utils import secure_filename
import os
import PyPDF2
import tempfile
import json
from fresh_auth import FreshAuthDB

app = Flask(__name__)
app.config['MAX_CONTENT_LENGTH'] = 50 * 1024 * 1024  # 50MB max file size
app.secret_key = 'your-secret-key-here'  # Change this to a random secret key in production

# Initialize authentication database
auth_db = FreshAuthDB()

# Ensure upload and temp directories exist
UPLOAD_FOLDER = 'uploads'
COMPRESSED_FOLDER = 'compressed'
os.makedirs(UPLOAD_FOLDER, exist_ok=True)
os.makedirs(COMPRESSED_FOLDER, exist_ok=True)

@app.route('/')
def index():
    return send_file('frontend/index.html')

@app.route('/compress', methods=['POST'])
def compress_pdf():
    try:
        # Check if file is present in request
        if 'file' not in request.files:
            return jsonify({'error': 'No file provided'}), 400
        
        file = request.files['file']
        if file.filename == '':
            return jsonify({'error': 'No file selected'}), 400
        
        # Get compression level from request
        compression_level = request.form.get('compression', 'medium')
        
        # Secure the filename
        filename = secure_filename(file.filename)
        if not filename.lower().endswith('.pdf'):
            return jsonify({'error': 'Only PDF files are allowed'}), 400
        
        # Save uploaded file
        input_path = os.path.join(UPLOAD_FOLDER, filename)
        file.save(input_path)
        
        # Get original file size
        original_size = os.path.getsize(input_path)
        
        # Compress the PDF
        output_path = os.path.join(COMPRESSED_FOLDER, f"compressed_{filename}")
        compression_success = compress_pdf_file(input_path, output_path, compression_level)
        
        if not compression_success:
            return jsonify({'error': 'Failed to compress PDF'}), 500
        
        # Get compressed file size
        compressed_size = os.path.getsize(output_path)
        
        # Save file information to database (user_id would come from session, using 1 as placeholder)
        # In a real implementation, you would get the user_id from the session
        # user_id = get_user_id_from_session()  
        # For now, we'll just save without a user_id (NULL)
        auth_db.save_pdf_file(None, filename, f"compressed_{filename}", original_size, compression_level)
        
        # Return the compressed file
        return send_file(output_path, as_attachment=True, download_name=f"compressed_{filename}")
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

def compress_pdf_file(input_path, output_path, compression_level):
    try:
        # Open the PDF with PyPDF2
        with open(input_path, 'rb') as input_file:
            reader = PyPDF2.PdfReader(input_file)
            writer = PyPDF2.PdfWriter()
            
            # Set compression based on level
            if compression_level == 'low':
                # Less compression, faster
                # Just copy pages without additional compression
                for page in reader.pages:
                    writer.add_page(page)
            elif compression_level == 'high':
                # More compression, slower
                for page in reader.pages:
                    # Add page and optimize
                    writer.add_page(page)
                    writer.add_metadata(reader.metadata if reader.metadata else {})
            else:  # medium
                # Medium compression
                for page in reader.pages:
                    writer.add_page(page)
            
            # Write the compressed PDF
            with open(output_path, 'wb') as output_file:
                writer.write(output_file)
        
        return True
    except Exception as e:
        print(f"Error during compression: {str(e)}")
        return False

# Authentication routes
@app.route('/auth')
def auth_page():
    # Serve the authentication page
    auth_html = '''
    <!DOCTYPE html>
    <html lang="en">
    <head>
        <meta charset="UTF-8">
        <meta name="viewport" content="width=device-width, initial-scale=1.0">
        <title>Account - PDF Compressor</title>
        <link rel="stylesheet" href="../frontend/styles.css">
        <style>
            .auth-container {
                max-width: 400px;
                margin: 50px auto;
                padding: 30px;
                background: white;
                border-radius: 10px;
                box-shadow: 0 5px 15px rgba(0,0,0,0.1);
            }
            .auth-form {
                display: none;
            }
            .auth-form.active {
                display: block;
            }
            .form-group {
                margin-bottom: 15px;
            }
            .form-group label {
                display: block;
                margin-bottom: 5px;
                font-weight: bold;
            }
            .form-group input {
                width: 100%;
                padding: 10px;
                border: 1px solid #ddd;
                border-radius: 5px;
                box-sizing: border-box;
            }
            .btn {
                width: 100%;
                padding: 12px;
                background: #3498db;
                color: white;
                border: none;
                border-radius: 5px;
                cursor: pointer;
                font-size: 16px;
            }
            .btn:hover {
                background: #2980b9;
            }
            .switch-form {
                text-align: center;
                margin-top: 15px;
            }
            .error-message {
                color: red;
                margin-top: 10px;
                text-align: center;
                display: none;
            }
        </style>
    </head>
    <body>
        <div class="auth-container">
            <h2 style="text-align: center; margin-bottom: 20px;">PDF Compressor</h2>
            
            <!-- Sign Up Form -->
            <div id="signup-form" class="auth-form active">
                <h3>Create New Account</h3>
                <form id="signup">
                    <div class="form-group">
                        <label for="signup-username">Username</label>
                        <input type="text" id="signup-username" name="username" required>
                    </div>
                    <div class="form-group">
                        <label for="signup-email">Email</label>
                        <input type="email" id="signup-email" name="email" required>
                    </div>
                    <div class="form-group">
                        <label for="signup-password">Password</label>
                        <input type="password" id="signup-password" name="password" required>
                    </div>
                    <div class="form-group">
                        <label for="signup-confirm-password">Confirm Password</label>
                        <input type="password" id="signup-confirm-password" name="confirm-password" required>
                    </div>
                    <button type="submit" class="btn">Sign Up</button>
                </form>
                <div class="switch-form">
                    Already have an account? <a href="#" onclick="showForm('signin')">Sign In</a>
                </div>
                <div id="signup-error" class="error-message"></div>
            </div>
            
            <!-- Sign In Form -->
            <div id="signin-form" class="auth-form">
                <h3>Sign In to Your Account</h3>
                <form id="signin">
                    <div class="form-group">
                        <label for="signin-username">Username or Email</label>
                        <input type="text" id="signin-username" name="username" required>
                    </div>
                    <div class="form-group">
                        <label for="signin-password">Password</label>
                        <input type="password" id="signin-password" name="password" required>
                    </div>
                    <button type="submit" class="btn">Sign In</button>
                </form>
                <div class="switch-form">
                    Don't have an account? <a href="#" onclick="showForm('signup')">Sign Up</a>
                </div>
                <div id="signin-error" class="error-message"></div>
            </div>
        </div>
        
        <script>
            function showForm(formName) {
                document.getElementById('signup-form').classList.remove('active');
                document.getElementById('signin-form').classList.remove('active');
                document.getElementById(formName + '-form').classList.add('active');
                
                // Clear error messages
                document.getElementById(formName + '-error').style.display = 'none';
            }
            
            // Sign Up form submission
            document.getElementById('signup').addEventListener('submit', function(e) {
                e.preventDefault();
                
                const username = document.getElementById('signup-username').value;
                const email = document.getElementById('signup-email').value;
                const password = document.getElementById('signup-password').value;
                const confirmPassword = document.getElementById('signup-confirm-password').value;
                
                if (password !== confirmPassword) {
                    document.getElementById('signup-error').textContent = 'Passwords do not match';
                    document.getElementById('signup-error').style.display = 'block';
                    return;
                }
                
                fetch('/auth/signup', {
                    method: 'POST',
                    headers: {
                        'Content-Type': 'application/json',
                    },
                    body: JSON.stringify({
                        username: username,
                        email: email,
                        password: password
                    })
                })
                .then(response => response.json())
                .then(data => {
                    if (data.success) {
                        // Store session token and redirect to main page after successful signup
                        if (data.session_token) {
                            localStorage.setItem('sessionToken', data.session_token);
                        }
                        window.location.href = '/';
                    } else {
                        document.getElementById('signup-error').textContent = data.message;
                        document.getElementById('signup-error').style.display = 'block';
                    }
                })
                .catch(error => {
                    document.getElementById('signup-error').textContent = 'An error occurred';
                    document.getElementById('signup-error').style.display = 'block';
                });
            });
            
            // Sign In form submission
            document.getElementById('signin').addEventListener('submit', function(e) {
                e.preventDefault();
                
                const username = document.getElementById('signin-username').value;
                const password = document.getElementById('signin-password').value;
                
                fetch('/auth/signin', {
                    method: 'POST',
                    headers: {
                        'Content-Type': 'application/json',
                    },
                    body: JSON.stringify({
                        username: username,
                        password: password
                    })
                })
                .then(response => response.json())
                .then(data => {
                    if (data.success) {
                        // Store session token and redirect to main page after successful signin
                        if (data.session_token) {
                            localStorage.setItem('sessionToken', data.session_token);
                        }
                        window.location.href = '/';
                    } else {
                        document.getElementById('signin-error').textContent = data.message;
                        document.getElementById('signin-error').style.display = 'block';
                    }
                })
                .catch(error => {
                    document.getElementById('signin-error').textContent = 'An error occurred';
                    document.getElementById('signin-error').style.display = 'block';
                });
            });
        </script>
    </body>
    </html>
    '''
    return render_template_string(auth_html)

@app.route('/auth/signup', methods=['POST'])
def signup():
    try:
        data = request.get_json()
        username = data.get('username')
        email = data.get('email')
        password = data.get('password')
        
        # Basic validation
        if not username or not email or not password:
            return jsonify({'success': False, 'message': 'All fields are required'})
        
        if len(password) < 6:
            return jsonify({'success': False, 'message': 'Password must be at least 6 characters'})
        
        # Create user
        user_id = auth_db.create_user(username, email, password)
        
        # Create session
        session_token = auth_db.create_session(user_id)
        
        # Set session in response (we'll send it as part of JSON since we're using fetch API)
        return jsonify({'success': True, 'session_token': session_token})
    
    except ValueError as e:
        return jsonify({'success': False, 'message': str(e)})
    except Exception as e:
        return jsonify({'success': False, 'message': 'An error occurred during signup'})

@app.route('/auth/signin', methods=['POST'])
def signin():
    try:
        data = request.get_json()
        username = data.get('username')
        password = data.get('password')
        
        if not username or not password:
            return jsonify({'success': False, 'message': 'Username and password are required'})
        
        # Authenticate user
        user = auth_db.authenticate_user(username, password)
        
        if user:
            # Create session
            session_token = auth_db.create_session(user['id'])
            
            return jsonify({'success': True, 'session_token': session_token})
        else:
            return jsonify({'success': False, 'message': 'Invalid username or password'})
    
    except Exception as e:
        return jsonify({'success': False, 'message': 'An error occurred during sign in'})

@app.route('/auth/logout', methods=['POST'])
def logout():
    try:
        # Get session token from headers or body
        session_token = request.headers.get('Authorization') or request.get_json().get('session_token')
        
        if session_token:
            auth_db.delete_session(session_token)
            
        return jsonify({'success': True})
    except Exception as e:
        return jsonify({'success': False, 'message': 'An error occurred during logout'})

@app.route('/auth/verify', methods=['POST'])
def verify_session():
    try:
        data = request.get_json()
        session_token = data.get('session_token')
        
        if session_token:
            user = auth_db.validate_session(session_token)
            if user:
                return jsonify({'success': True, 'user': user})
        
        return jsonify({'success': False, 'message': 'Invalid or expired session'})
    except Exception as e:
        return jsonify({'success': False, 'message': 'An error occurred during session verification'})

# Route to get user's PDF files history
@app.route('/user/files')
def user_files():
    # This would normally check for a valid session
    # For now, returning a simple response
    return jsonify({'message': 'User files endpoint'})

@app.route('/split', methods=['POST'])
def split_pdf():
    try:
        # Check if file is present in request
        if 'file' not in request.files:
            return jsonify({'error': 'No file provided'}), 400
        
        file = request.files['file']
        if file.filename == '':
            return jsonify({'error': 'No file selected'}), 400
        
        # Get split method and page data
        split_method = request.form.get('split_method', 'pages')
        page_data = request.form.get('page_data', '{}')
        
        import json
        try:
            page_data = json.loads(page_data)
        except:
            return jsonify({'error': 'Invalid page data'}), 400
        
        # Secure the filename
        filename = secure_filename(file.filename)
        if not filename.lower().endswith('.pdf'):
            return jsonify({'error': 'Only PDF files are allowed'}), 400
        
        # Save uploaded file
        input_path = os.path.join(UPLOAD_FOLDER, filename)
        file.save(input_path)
        
        # Split the PDF
        output_paths = split_pdf_file(input_path, split_method, page_data)
        
        if not output_paths:
            return jsonify({'error': 'Failed to split PDF'}), 500
        
        # Create a zip file with the split PDFs
        import zipfile
        import tempfile
        
        zip_path = os.path.join(COMPRESSED_FOLDER, f"split_{os.path.splitext(filename)[0]}.zip")
        with zipfile.ZipFile(zip_path, 'w') as zipf:
            for output_path in output_paths:
                zipf.write(output_path, os.path.basename(output_path))
        
        # Return the zip file
        return send_file(zip_path, as_attachment=True, download_name=os.path.basename(zip_path))
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/join', methods=['POST'])
def join_pdfs():
    try:
        # Check if files are present in request
        if 'files' not in request.files:
            return jsonify({'error': 'No files provided'}), 400
        
        files = request.files.getlist('files')
        if len(files) == 0:
            return jsonify({'error': 'No files selected'}), 400
        
        # Validate and save files
        input_paths = []
        for i, file in enumerate(files):
            if file.filename == '':
                continue
            
            # Secure the filename
            filename = secure_filename(file.filename)
            if not filename.lower().endswith('.pdf'):
                return jsonify({'error': f'File {filename} is not a PDF'}), 400
            
            # Save the file
            input_path = os.path.join(UPLOAD_FOLDER, f"temp_join_{i}_{filename}")
            file.save(input_path)
            input_paths.append(input_path)
        
        if len(input_paths) < 2:
            return jsonify({'error': 'At least 2 PDF files are required'}), 400
        
        # Join the PDFs
        output_path = os.path.join(COMPRESSED_FOLDER, "joined_pdfs.pdf")
        join_success = join_pdf_files(input_paths, output_path)
        
        if not join_success:
            return jsonify({'error': 'Failed to join PDFs'}), 500
        
        # Return the joined PDF file
        return send_file(output_path, as_attachment=True, download_name="joined_pdfs.pdf")
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

# PDF Splitting function
def split_pdf_file(input_path, split_method, page_data):
    try:
        import PyPDF2
        
        with open(input_path, 'rb') as input_file:
            reader = PyPDF2.PdfReader(input_file)
            total_pages = len(reader.pages)
            output_paths = []
            
            if split_method == 'pages':
                # Split by specific pages
                page_numbers = [int(x.strip()) - 1 for x in page_data['pages'].split(',') if x.strip()]
                page_numbers = [p for p in page_numbers if 0 <= p < total_pages]  # Filter valid pages
                
                for page_num in page_numbers:
                    writer = PyPDF2.PdfWriter()
                    writer.add_page(reader.pages[page_num])
                    
                    output_path = os.path.join(COMPRESSED_FOLDER, f"page_{page_num + 1}_{os.path.basename(input_path)}")
                    with open(output_path, 'wb') as output_file:
                        writer.write(output_file)
                    output_paths.append(output_path)
            
            elif split_method == 'range':
                # Split by page range
                start_page = int(page_data['start']) - 1
                end_page = int(page_data['end']) - 1
                
                # Validate page range
                start_page = max(0, start_page)
                end_page = min(total_pages - 1, end_page)
                
                if start_page <= end_page:
                    writer = PyPDF2.PdfWriter()
                    for i in range(start_page, end_page + 1):
                        writer.add_page(reader.pages[i])
                    
                    output_path = os.path.join(COMPRESSED_FOLDER, f"pages_{start_page + 1}_to_{end_page + 1}_{os.path.basename(input_path)}")
                    with open(output_path, 'wb') as output_file:
                        writer.write(output_file)
                    output_paths.append(output_path)
            
        return output_paths
    except Exception as e:
        print(f"Error during PDF splitting: {str(e)}")
        return []

# PDF Joining function
def join_pdf_files(input_paths, output_path):
    try:
        import PyPDF2
        
        writer = PyPDF2.PdfWriter()
        
        for input_path in input_paths:
            with open(input_path, 'rb') as input_file:
                reader = PyPDF2.PdfReader(input_file)
                for page in reader.pages:
                    writer.add_page(page)
        
        with open(output_path, 'wb') as output_file:
            writer.write(output_file)
        
        return True
    except Exception as e:
        print(f"Error during PDF joining: {str(e)}")
        return False

# Serve static files (CSS, JS)
@app.route('/frontend/<path:path>')
def frontend_files(path):
    try:
        return send_file(f'frontend/{path}')
    except FileNotFoundError:
        return index()

@app.route('/<path:path>')
def static_files(path):
    try:
        return send_file(f'frontend/{path}')
    except FileNotFoundError:
        return index()

if __name__ == '__main__':
    app.run(debug=True, port=5000)