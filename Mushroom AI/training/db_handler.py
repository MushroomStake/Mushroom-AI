import mysql.connector
from mysql.connector import Error

class DBHandler:
    def __init__(self, host='localhost', user='root', password='', database='training_model'):
        self.host = host
        self.user = user
        self.password = password
        self.database = database
        self.connection = None
        self.setup_database()

    def create_connection(self, db_name=None):
        try:
            connection = mysql.connector.connect(
                host=self.host,
                user=self.user,
                password=self.password,
                database=db_name
            )
            return connection
        except Error as e:
            print(f"Error connecting to MySQL: {e}")
            return None

    def setup_database(self):
        # Connect to server (no DB) to create DB if not exists
        conn = self.create_connection()
        if conn:
            cursor = conn.cursor()
            try:
                cursor.execute(f"CREATE DATABASE IF NOT EXISTS {self.database}")
                print(f"Database '{self.database}' checked/created.")
            except Error as e:
                print(f"Error creating database: {e}")
            finally:
                cursor.close()
                conn.close()

        # Connect to DB to create table
        self.connection = self.create_connection(self.database)
        if self.connection:
            cursor = self.connection.cursor()
            create_table_query = """
            CREATE TABLE IF NOT EXISTS chat_logs (
                id INT AUTO_INCREMENT PRIMARY KEY,
                user_input TEXT NOT NULL,
                ai_response TEXT NOT NULL,
                timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
            """
            try:
                cursor.execute(create_table_query)
                self.connection.commit()
                print("Table 'chat_logs' checked/created.")
            except Error as e:
                print(f"Error creating table: {e}")

    def log_conversation(self, user_input, ai_response):
        if not self.connection or not self.connection.is_connected():
            self.connection = self.create_connection(self.database)
            
        if self.connection:
            try:
                cursor = self.connection.cursor()
                query = "INSERT INTO chat_logs (user_input, ai_response) VALUES (%s, %s)"
                cursor.execute(query, (user_input, ai_response))
                self.connection.commit()
                # print("Conversation logged to database.")
            except Error as e:
                print(f"Failed to log conversation: {e}")

    def close(self):
        if self.connection and self.connection.is_connected():
            self.connection.close()
