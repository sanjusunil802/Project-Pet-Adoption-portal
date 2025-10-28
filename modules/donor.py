import psycopg2
from tabulate import tabulate
from getpass import getpass



DB_CONFIG = {
    "dbname": "Pet_adoptiondb",      
    "user": "postgres",         
    "password": "195518", 
    "host": "localhost",        
    "port": "5432"              
}

def get_db_connection():
    """Helper function to get a PostgreSQL connection."""
    try:
        conn = psycopg2.connect(**DB_CONFIG)
        return conn
    except psycopg2.Error as e:
        print(f"Error connecting to PostgreSQL: {e}")
        
        return None
def signup():
    conn = get_db_connection()
    if not conn:
        return
    
    cursor = conn.cursor()
    try:
        name = input("Name: ")
        email = input("Email: ")
        password = getpass("Password: ")

        while True:
            mobile = input("Mobile number: ")
            if mobile.isdigit() and len(mobile) == 10:
                break
            print(" Invalid mobile number! Please enter exactly 10 digits.")

        address = input("Address: ")

        while True:
            aadhaar = input("Aadhaar: ")
            if aadhaar.isdigit() and len(aadhaar) == 12:
                break
            print(" Invalid aadhaar number! Please enter exactly 12 digits.")

        
        cursor.execute("""
            INSERT INTO users (name, email, password, mobile, address, aadhaar, role)
            VALUES (%s, %s, %s, %s, %s, %s, %s)
        """, (name, email, password, mobile, address, aadhaar, "Donor")) 

        conn.commit()
        print(" Donor Registered Successfully!")
        seller_auth_flow()

    except psycopg2.IntegrityError:
        print(f" Registration failed: Email '{email}' already exists or Aadhaar is duplicated.")
        conn.rollback()
    except (Exception, psycopg2.Error) as e:
        print(" Registration failed:", e)
        conn.rollback()
    finally:
        cursor.close()
        conn.close()

def login():
    conn = get_db_connection()
    if not conn:
        return None
        
    cursor = conn.cursor()
    try:
        email = input("Email: ")
        password = getpass("Password: ")
    
        cursor.execute("SELECT * FROM users WHERE email=%s AND password=%s AND role='Donor'", (email, password))
        seller = cursor.fetchone()

        if seller:
            print(" Donor login successful")
            return seller
        else:
            print(" Invalid credentials")
            return None
    except (Exception, psycopg2.Error) as e:
        print(f"Login error: {e}")
        return None
    finally:
        cursor.close()
        conn.close()

def update_profile(seller_id):
    conn = get_db_connection()
    if not conn:
        return
        
    cursor = conn.cursor()
    try:
        print("\n--- Update Profile ---")
        name = input("New Name (leave blank to skip): ")
        email = input("New Email (leave blank to skip): ")
        password = getpass("New Password (leave blank to skip): ") 
        
        mobile = input("New Mobile number (leave blank to skip): ")
        if mobile and (not mobile.isdigit() or len(mobile) != 10):
            print(" Invalid mobile number. Update cancelled.")
            return

        address = input("New Address (leave blank to skip): ")
        
        updates = {}
        if name: updates["name"] = name
        if email: updates["email"] = email
        if password: updates["password"] = password
        if mobile: updates["mobile"] = mobile
        if address: updates["address"] = address

        if updates:
            
            set_clause = ", ".join([f"{col}=%s" for col in updates.keys()])
            values = list(updates.values()) + [seller_id]
            
            cursor.execute(f"UPDATE users SET {set_clause} WHERE id=%s", values)
            conn.commit()
            print(" Profile updated successfully.")
        else:
            print(" No changes made.")

    except psycopg2.IntegrityError:
        print(" Update failed: Email already exists.")
        conn.rollback()
    except (Exception, psycopg2.Error) as e:
        print(f"Error updating profile: {e}")
        conn.rollback()
    finally:
        cursor.close()
        conn.close()

def add_pet(seller_id):
    conn = get_db_connection()
    if not conn:
        return
        
    cursor = conn.cursor()
    try:
        animal = input("Animal: ")
        breed = input("Breed: ")
        
        while True:
            try:
                age = int(input("Age: "))
                if age >= 0:
                    break
                else:
                    print("Age must be non-negative.")
            except ValueError:
                print("Invalid age. Please enter a number.")
                
        gender = input("Gender (Male/Female): ").capitalize()
        colour = input("Colour: ")
        
        while True:
            vaccinated = input("Is the pet vaccinated? (Yes/No): ").capitalize()
            if vaccinated in ['Yes', 'No']:
                break
            print("Invalid input. Please enter 'Yes' or 'No'.")

        adoption_type = input("Adoption Type (Free/Paid): ").capitalize()
        price = 0.0
        if adoption_type == "Paid":
            while True:
                try:
                    price = float(input("Enter Price: "))
                    if price >= 0:
                        break
                    else:
                        print("Price must be non-negative.")
                except ValueError:
                    print("Invalid price. Please enter a number.")
        
        cursor.execute("""
            INSERT INTO pets (seller_id, animal, breed, age, gender, colour, vaccinated, status, adoption_type, price)
            VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
        """, (seller_id, animal, breed, age, gender, colour, vaccinated, 1, adoption_type, price))

        conn.commit()
        print(" Pet added successfully.")

    except (Exception, psycopg2.Error) as e:
        print(f"Error adding pet: {e}")
        conn.rollback()
    finally:
        cursor.close()
        conn.close()

def view_pets(seller_id):
    conn = get_db_connection()
    if not conn:
        return
        
    cursor = conn.cursor()
    try:
    
        cursor.execute("""
            SELECT pets.id, pets.animal, pets.breed, pets.age, pets.gender, pets.colour, pets.vaccinated, pets.status, pets.adoption_type, pets.price, users.name, users.mobile
            FROM pets
            JOIN users ON pets.seller_id = users.id
            WHERE pets.seller_id=%s
        """, (seller_id,))
        rows = cursor.fetchall()
        
        formatted = []
        for row in rows:
            
            status_text = {1: "Available", 2: "Adopted", 3: "Pending"}.get(row[7], "Unknown")
            formatted.append([
                row[0], row[1], row[2], row[3], row[4], row[5], row[6], status_text, row[8], row[9], row[10], row[11]
            ])

        if formatted:
            print(tabulate(formatted, headers=[
                "ID","Animal","Breed","Age","Gender","Colour","Vaccinated","Status","Adoption Type","Price","Donor Name","Donor Mobile"],tablefmt="grid"))
        else:
            print(" No pets found for this donor.")
            
    except (Exception, psycopg2.Error) as e:
        print(f"Error viewing pets: {e}")
    finally:
        cursor.close()
        conn.close()

def delete_pet(seller_id):
    conn = get_db_connection()
    if not conn:
        return
        
    cursor = conn.cursor()
    try:
        
        cursor.execute("""
            SELECT id, animal, breed, age, gender, colour, vaccinated, status, adoption_type, price
            FROM pets WHERE seller_id=%s
        """, (seller_id,))
        rows = cursor.fetchall()

        if not rows:
            print(" No pets found for this donor.")
            return
            
        formatted = []
        for row in rows:
            status = {1: "Available", 2: "Adopted", 3: "Pending"}.get(row[7], "Unknown")
            formatted.append([
                row[0], row[1], row[2], row[3], row[4], row[5], row[6], status, row[8], row[9]
            ])
        print(tabulate(formatted, headers=[
            "ID","Animal","Breed","Age","Gender","Colour","Vaccinated","Status","Adoption Type","Price"
        ], tablefmt="grid"))

        pet_id = input("\nEnter Pet ID to delete: ")
        
        cursor.execute("DELETE FROM pets WHERE id=%s AND seller_id=%s", (pet_id, seller_id))
        conn.commit()
        
        if cursor.rowcount > 0:
            print(f" Pet ID {pet_id} deleted successfully.")
        else:
            print(" No matching pet found or you don't have permission to delete it.")

    except (Exception, psycopg2.Error) as e:
        print(f"Error deleting pet: {e}")
        conn.rollback()
    finally:
        cursor.close()
        conn.close()

def update_pet(seller_id):
    conn = get_db_connection()
    if not conn:
        return
        
    cursor = conn.cursor()
    try:
        pet_id = input("Enter Pet ID to update: ")

        print("\n--- Update Pet ---")
        
        new_status = input("New Status (1=Available, 2=Adopted, 3=Pending, blank=skip): ")
        vaccinated = input("Vaccinated? (Yes/No, blank=skip): ")
        adoption_type = input("Adoption Type (Free/Paid, blank=skip): ")

        updates = {}

    
        if new_status:
            if new_status.isdigit() and int(new_status) in [1, 2, 3]:
                updates["status"] = int(new_status)
            else:
                print(" Invalid status! Skipping status update.")

        
        if vaccinated:
            vaccinated = vaccinated.capitalize()
            if vaccinated in ["Yes", "No"]:
                updates["vaccinated"] = vaccinated
            else:
                print(" Invalid vaccination status! Skipping.")

        
        if adoption_type:
            adoption_type = adoption_type.capitalize()
            if adoption_type in ["Free", "Paid"]:
                updates["adoption_type"] = adoption_type
                if adoption_type == "Paid":
                    try:
                        price = float(input("Enter New Price: "))
                        updates["price"] = price
                    except ValueError:
                        print(" Invalid price! Skipping price update.")
                else:
                    updates["price"] = 0.0
            else:
                print(" Invalid adoption type! Must be 'Free' or 'Paid'. Skipping.")


        if updates:
            
            set_clause = ", ".join([f"{col}=%s" for col in updates.keys()])
            values = list(updates.values()) + [pet_id, seller_id]

            cursor.execute(f"UPDATE pets SET {set_clause} WHERE id=%s AND seller_id=%s", values)
            conn.commit()
            
            if cursor.rowcount > 0:
                print(" Pet updated successfully.")
            else:
                print(" Pet not found or you don't have permission to update it.")
        else:
            print("⚠ No changes made.")

    except (Exception, psycopg2.Error) as e:
        print(f"Error updating pet: {e}")
        conn.rollback()
    finally:
        cursor.close()
        conn.close()

def seller_dashboard(seller_id):
    while True:
        print("\n--- Donor Dashboard ---")
        print("1. Add Pet")
        print("2. View Pets")
        print("3. Update Pet")
        print("4. Delete Pet")
        print("5. Update Profile")
        print("6. Logout")
        choice = input("Choose: ")
        if choice == "1":
            add_pet(seller_id)
        elif choice == "2":
            view_pets(seller_id)
        elif choice == "3":
            update_pet(seller_id)
        elif choice == "4":
            delete_pet(seller_id)
        elif choice == "5":
            update_profile(seller_id)
        elif choice == "6":
            break


def seller_auth_flow():
    print("\n--- Donor Authentication ---")
    print("1. Sign Up")
    print("2. Sign In")
    print("3. Back to Main Menu")
    ch = input("Choose: ")

    if ch == "1":
        signup()
    elif ch == "2":
        seller = login()
        if seller:
            seller_dashboard(seller[0])
    elif ch == "3":
        return