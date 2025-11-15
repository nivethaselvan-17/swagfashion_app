from flask import Flask, request, jsonify
from PIL import Image
import io
import base64
import numpy as np
import cv2
import os
import sqlite3

app = Flask(__name__)

# Database setup (using SQLite)
DATABASE = 'database.db'

def get_db_connection():
    conn = sqlite3.connect(DATABASE)
    conn.row_factory = sqlite3.Row
    return conn

def create_db():
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS dresses (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            image_path TEXT NOT NULL
        )
    ''')
    conn.commit()
    conn.close()

create_db()

# Sample dress data (replace with database queries)
dresses = [
    {'id': 1, 'name': 'Red Dress', 'image_path': 'red_dress.jpg'},
    {'id': 2, 'name': 'Blue Dress', 'image_path': 'blue_dress.jpg'},
    {'id': 3, 'name': 'Green Dress', 'image_path': 'green_dress.jpg'}
]

# Route to get all dresses
@app.route('/dresses', methods=['GET'])
def get_dresses():
    conn = get_db_connection()
    dresses = conn.execute('SELECT * FROM dresses').fetchall()
    conn.close()
    return jsonify([dict(dress) for dress in dresses])

def base64_to_image(base64_string):
    """Converts a base64 string to a PIL Image object."""
    try:
        image_data = base64.b64decode(base64_string.split(',')[1])  # Remove data:image/png;base64,
        image = Image.open(io.BytesIO(image_data))
        return image
    except Exception as e:
        print(f"Error decoding base64 image: {e}")
        return None

def image_to_base64(image):
    """Converts a PIL Image object to a base64 string."""
    buffered = io.BytesIO()
    image.save(buffered, format="PNG")
    img_str = base64.b64encode(buffered.getvalue()).decode()
    return img_str

@app.route('/try_on', methods=['POST'])
def try_on():
    """
    This is the *core* of the virtual try-on functionality.
    It receives the user image and dress ID, performs (simplified) image processing,
    and returns the resulting image.
    """
    try:
        data = request.get_json()
        user_image_base64 = data['userImage']
        dress_id = int(data['dressId'])

        # 1. Load the images
        user_image = base64_to_image(user_image_base64)
        if user_image is None:
            return jsonify({'error': 'Invalid user image data'}), 400

        # get the dress image path from db
        conn = get_db_connection()
        dress = conn.execute('SELECT image_path FROM dresses WHERE id = ?', (dress_id,)).fetchone()
        conn.close()

        if dress is None:
            return jsonify({'error': 'Dress not found'}), 404

        dress_image_path = dress['image_path']
        dress_image = Image.open(dress_image_path)

        # 2.  Simplified "Try-On" Logic (Replace with advanced AI if needed)
        #    For this example, we'll just resize the dress and overlay it on the user's image.
        user_image = user_image.convert("RGBA")
        dress_image = dress_image.convert("RGBA")

        # Resize the dress to a suitable size (adjust as needed)
        new_height = int(user_image.height / 2)  # Adjust as needed
        ratio = float(dress_image.width) / dress_image.height
        new_width = int(new_height * ratio)

        dress_image = dress_image.resize((new_width, new_height), Image.Resampling.LANCZOS) # Use Image.Resampling.LANCZOS

        # Overlay the dress on the user's image (positioning is very basic)
        # Adjust the position (x, y) as needed
        x = int(user_image.width / 2 - new_width / 2)
        y = int(user_image.height / 2 - new_height / 2)
        user_image.paste(dress_image, (x, y), dress_image)  # Use dress_image as mask

        # 3. Convert the result back to base64
        processed_image_base64 = image_to_base64(user_image)

        return jsonify({'resultImage': 'data:image/png;base64,' + processed_image_base64})

    except Exception as e:
        print(f"Error during try-on: {e}")
        return jsonify({'error': str(e)}), 500

if __name__ == '__main__':
    #add some sample dresses data to database
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("INSERT INTO dresses (name, image_path) VALUES (?, ?)", ('Red Dress', 'red_dress.jpg'))
    cursor.execute("INSERT INTO dresses (name, image_path) VALUES (?, ?)", ('Blue Dress', 'blue_dress.jpg'))
    cursor.execute("INSERT INTO dresses (name, image_path) VALUES (?, ?)", ('Green Dress', 'green_dress.jpg'))
    conn.commit()
    conn.close()
    app.run(debug=True)
