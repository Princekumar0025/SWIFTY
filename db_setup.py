import mysql.connector
from mock_data import food_items_full
import os
from dotenv import load_dotenv

load_dotenv()

DB_CONFIG = {
    'host': os.getenv('DB_HOST', 'localhost'),
    'user': os.getenv('DB_USER', 'root'), # adjust as needed
    'password': os.getenv('DB_PASSWORD', '@prince'), # adjust as needed
    'database': os.getenv('DB_NAME', 'food_modern')
}

def setup_database():
    try:
        # Connect to MySQL server without database selected to create it if it doesn't exist
        print(f"Connecting to MySQL server at {DB_CONFIG['host']} as {DB_CONFIG['user']}...")
        db_server = mysql.connector.connect(
            host=DB_CONFIG['host'],
            user=DB_CONFIG['user'],
            password=DB_CONFIG['password']
        )
        cursor = db_server.cursor()
        
        db_name = DB_CONFIG['database']
        print(f"Creating database {db_name} if not exists...")
        cursor.execute(f"CREATE DATABASE IF NOT EXISTS {db_name}")
        db_server.close()

        # Connect to the specific database
        db = mysql.connector.connect(**DB_CONFIG)
        cursor = db.cursor()

        print("Creating tables...")
        # 1. Users Table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS users (
                id INT AUTO_INCREMENT PRIMARY KEY,
                email VARCHAR(255) UNIQUE NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')

        # 2. Food Options (The real menu for customers to order from)
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS food_options (
                id INT AUTO_INCREMENT PRIMARY KEY,
                name VARCHAR(255) NOT NULL,
                tags VARCHAR(255),
                rating FLOAT,
                prep_time INT,
                price DECIMAL(10, 2),
                img_url VARCHAR(500),
                quality TEXT
            )
        ''')

        # 3. Orders Table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS orders (
                id INT AUTO_INCREMENT PRIMARY KEY,
                tracking_id VARCHAR(50) UNIQUE NOT NULL,
                user_email VARCHAR(255) NOT NULL,
                address TEXT NOT NULL,
                total_price DECIMAL(10, 2) NOT NULL,
                status VARCHAR(50) DEFAULT 'Order Placed',
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')

        # 4. Order Items Table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS order_items (
                id INT AUTO_INCREMENT PRIMARY KEY,
                order_id INT NOT NULL,
                food_id INT NOT NULL,
                quantity INT DEFAULT 1,
                price_at_time DECIMAL(10, 2) NOT NULL,
                FOREIGN KEY (order_id) REFERENCES orders(id) ON DELETE CASCADE,
                FOREIGN KEY (food_id) REFERENCES food_options(id)
            )
        ''')

        # The admin learning tables from the original prototype
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS Customer (
                c_id INT PRIMARY KEY,
                C_name VARCHAR(255),
                cphone VARCHAR(50),
                payment INT,
                pstatus VARCHAR(50),
                email VARCHAR(255),
                orderid VARCHAR(50),
                date DATE
            )
        ''')

        cursor.execute('''
            CREATE TABLE IF NOT EXISTS Employee (
                Emp_id INT PRIMARY KEY,
                ename VARCHAR(255),
                emp_g VARCHAR(10),
                eage INT,
                emp_phone VARCHAR(50),
                pwd VARCHAR(255)
            )
        ''')

        cursor.execute('''
            CREATE TABLE IF NOT EXISTS Food (
                Food_id INT PRIMARY KEY,
                Foodname VARCHAR(255),
                Food_size VARCHAR(50),
                prize DECIMAL(10,2)
            )
        ''')

        print("Seeding food_options with 70 items...")
        cursor.execute("SELECT COUNT(*) FROM food_options")
        count = cursor.fetchone()[0]
        if count == 0:
            insert_query = """
                INSERT INTO food_options (id, name, tags, rating, prep_time, price, img_url, quality)
                VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
            """
            for item in food_items_full:
                cursor.execute(insert_query, (
                    item['id'], item['name'], item['tags'], item['rating'], 
                    item['time'], item['price'], item['img'], item['quality']
                ))
            print("Seed complete.")
        else:
            print("food_options already seeded.")

        db.commit()
        db.close()
        print("Database setup successfully!")

    except mysql.connector.Error as err:
        print(f"Error: {err}")
        print("Please check your MySQL username and password in DB_CONFIG.")

if __name__ == '__main__':
    setup_database()
