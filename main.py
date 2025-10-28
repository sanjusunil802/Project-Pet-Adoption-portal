import psycopg2 
from modules import admin, donor, adopter 
import sys
import datetime

def generate_certificate(pet_id, adopter_name, adoption_date):
    """
    Placeholder function to simulate generating an adoption certificate.
    In a real application, this would likely create a PDF or document.
    """
    print(f"\n[CERTIFICATE GENERATION STUB]")
    print(f"Certificate for Pet ID {pet_id} issued to {adopter_name}.")
    print(f"Adoption Date: {adoption_date.strftime('%Y-%m-%d')}")
    print(f"File: certificate_{pet_id}_{datetime.datetime.now().year}.pdf")
    print("[END CERTIFICATE STUB]")
    return True


DB_CONFIG = {
    "dbname": "Pet_adoptiondb",      
    "user": "postgres",         
    "password": "195518", 
    "host": "localhost",        
    "port": "5432"              
}


def setup_db():
    """Drops existing tables and creates the fresh schema for PostgreSQL, including the default admin user."""
    conn = None
    cursor = None
    try:
        
        conn = psycopg2.connect(**DB_CONFIG)
        cursor = conn.cursor()

        
        print("Dropping existing tables (if any)...")
        cursor.execute("DROP TABLE IF EXISTS adopter_preferences CASCADE")
        cursor.execute("DROP TABLE IF EXISTS adoptions CASCADE")
        cursor.execute("DROP TABLE IF EXISTS pets CASCADE")
        cursor.execute("DROP TABLE IF EXISTS users CASCADE")
        

        print("Creating database schema...")

        # USERS TABLE

        cursor.execute("""
        CREATE TABLE users (
            id SERIAL PRIMARY KEY,
            name TEXT NOT NULL,
            email TEXT UNIQUE NOT NULL,
            password TEXT NOT NULL,
            mobile TEXT,
            address TEXT,
            aadhaar TEXT UNIQUE, 
            role TEXT CHECK(role IN ('Donor','Adopter','Admin')) NOT NULL
        )
        """)
        
        # PETS TABLE

        cursor.execute("""
        CREATE TABLE pets (
            id SERIAL PRIMARY KEY,
            seller_id INTEGER,
            animal TEXT NOT NULL,
            breed TEXT,
            age INTEGER,
            gender TEXT,
            colour TEXT,
            vaccinated TEXT CHECK(vaccinated IN ('Yes','No')) DEFAULT 'No',
            status INTEGER CHECK(status IN (1,2,3)) DEFAULT 1, -- 1=Available, 2=Adopted, 3=Pending
            adoption_type TEXT CHECK(adoption_type IN ('Free','Paid')),
            price REAL DEFAULT 0,
            FOREIGN KEY (seller_id) REFERENCES users(id) ON DELETE SET NULL
        )
        """)

        # ADOPTIONS TABLE
        
        cursor.execute("""
        CREATE TABLE adoptions (
            id SERIAL PRIMARY KEY,
            buyer_id INTEGER,
            pet_id INTEGER,
            adoption_date TIMESTAMPTZ DEFAULT CURRENT_TIMESTAMP,
            is_approved INTEGER DEFAULT 0, -- 0=Pending, 1=Approved, 2=Rejected (using INTEGER for PostgreSQL consistency)
            FOREIGN KEY (buyer_id) REFERENCES users(id) ON DELETE CASCADE,
            FOREIGN KEY (pet_id) REFERENCES pets(id) ON DELETE CASCADE
        )
        """)

        # ADOPTERS PREFERENCE TABLE
        
        cursor.execute("""
        CREATE TABLE adopter_preferences (
            adopter_id INTEGER PRIMARY KEY, 
            animal TEXT,
            breed TEXT,
            age TEXT,
            gender TEXT,
            FOREIGN KEY (adopter_id) REFERENCES users(id) ON DELETE CASCADE
        )
        """)
        

        cursor.execute("""
        INSERT INTO users (name, email, password, role) 
        VALUES (%s, %s, %s, %s)
        ON CONFLICT (email) DO NOTHING
        """, ('Admin', 'admin@example.com', 'adminpass', 'Admin'))


        conn.commit()
        print("\n---- WELCOME TO THE PORTAL ----")
        print("✅ PostgreSQL database schema created and initialized successfully.")
    except psycopg2.Error as e:
        print(f"🚨 Error connecting to or setting up the database: {e}")
        print("Please ensure PostgreSQL is running and your DB_CONFIG is correct.")
        sys.exit(1)
    finally:
        if cursor:
            cursor.close()
        if conn:
            conn.close()

def main():
    """Handles the main menu flow of the application."""
    while True:
        print("\n====== Pet Adoption Portal ======")
        print("\n1. Admin")
        print("2. Donor")
        print("3. Adopter")
        print("4. Exit")
        choice = input("Choose: ")

        try:
            if choice == "1":
                
                admin.admin_auth_flow() 
            elif choice == "2":
              
                donor.seller_auth_flow()
            elif choice == "3":
                
                adopter.adopter_auth_flow() 
            elif choice == "4":
                print(" Exiting portal...")
                break
            else:
                print(" Invalid choice")
        except NameError as e:
            print(f"Module Error: {e}. Ensure all modules (admin, donor, adopter) are correctly implemented.")

if __name__ == "__main__":
    setup_db()
    main()
