import os
from flask import Flask, request, jsonify
from flask_cors import CORS 
import pymysql
from datetime import datetime, timedelta

app = Flask(__name__)
CORS(app)
# --- Database Connection Configuration from Environment Variables ---
db_host = os.environ.get('DB_HOST')
db_user = os.environ.get('DB_USER')
db_password = os.environ.get('DB_PASSWORD')
db_name = os.environ.get('DB_NAME')

@app.route('/health')
def health_Check():
    return 'Healthy'

@app.route('/', methods=['POST'])
def add_user():
    data = request.get_json()
    email = data.get('email')
    username = data.get('username')

    # Basic input validation
    if not email or not username:
        return jsonify({'error': 'Email and username are required.'}), 400

    connection = None
    try:
        # Establish database connection
        connection = pymysql.connect(
            host=db_host,
            user=db_user,
            password=db_password,
            database=db_name,
            cursorclass=pymysql.cursors.DictCursor,
            connect_timeout=10
        )
        with connection.cursor() as cursor:
            # Check if username or email already exists
            sql_check = "SELECT 1 FROM users WHERE user_name = %s OR email_id = %s"
            cursor.execute(sql_check, (username, email))
            if cursor.fetchone():
                return jsonify({'error': 'Username or email already exists.'}), 409

            # SQL to insert new user
            sql_insert = "INSERT INTO users (user_name, email_id) VALUES (%s, %s)"
            insert_query = "INSERT INTO user_requests ( user_name, user_email,timestamp,message) VALUES ( %s, %s, NOW(),%s);"
            cursor.execute(insert_query, (username, email,"new user"))
            cursor.execute(sql_insert, (username, email))
        connection.commit()
        return jsonify({'message': 'User added successfully!'}), 201
    except pymysql.MySQLError as e:
        app.logger.error(f"Database error: {e}")
        return jsonify({'error': 'A database error occurred.'}), 500
    except Exception as e:
        app.logger.error(f"An unexpected error occurred: {e}")
        return jsonify({'error': 'An unexpected server error occurred.'}), 500
    finally:
        if connection:
            connection.close()

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=80)