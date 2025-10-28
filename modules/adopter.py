import psycopg2
from tabulate import tabulate
from getpass import getpass
import datetime
import sys 


DB_CONFIG = {
    "dbname": "Pet_adoptiondb",
    "user": "postgres",
    "password": "195518",
    "host": "localhost",
    "port": "5432"
}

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

def get_db_connection():
    """Helper function to get a PostgreSQL connection."""
    try:
        conn = psycopg2.connect(**DB_CONFIG)
        return conn
    except psycopg2.Error as e:
        print(f"Error connecting to PostgreSQL: {e}")
        
        sys.exit(1)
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
            INSERT INTO users (name,email,password,mobile,address,aadhaar,role)
            VALUES (%s, %s, %s, %s, %s, %s, %s)
            RETURNING id
        """, (name, email, password, mobile, address, aadhaar, "Adopter"))
        
        adopter_id = cursor.fetchone()[0]

        
        cursor.execute("""
            INSERT INTO adopter_preferences (adopter_id, animal, breed, age, gender)
            VALUES (%s, %s, %s, %s, %s)
            ON CONFLICT DO NOTHING -- If this row already existed for some reason
        """, (adopter_id, None, None, None, None))

        conn.commit()
        print(" Adopter Registered Successfully!")
        adopter_auth_flow()

    except psycopg2.IntegrityError:
        print(f" Registration failed: Email '{email}' or Aadhaar already exists.")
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
    
        cursor.execute("SELECT * FROM users WHERE email=%s AND password=%s AND role='Adopter'", (email, password))
        adopter = cursor.fetchone()

        if adopter:
            print(" Adopter login successful")
            return adopter
        else:
            print(" Invalid credentials")
            return None
    except (Exception, psycopg2.Error) as e:
        print(f"Login error: {e}")
        return None
    finally:
        cursor.close()
        conn.close()
    
def view_available_pets(adopter_id=None):
    conn = get_db_connection()
    if not conn:
        return
        
    cursor = conn.cursor()
    try:
        base_query = """
            SELECT pets.id, pets.animal, pets.breed, pets.age, pets.gender, pets.vaccinated, pets.status, pets.adoption_type, pets.price, users.name, users.mobile
            FROM pets
            JOIN users ON pets.seller_id = users.id
            WHERE pets.status=1
        """
        params = []
        
        if adopter_id:
            
            cursor.execute("SELECT animal, breed, age, gender FROM adopter_preferences WHERE adopter_id=%s", (adopter_id,))
            pref = cursor.fetchone()

            if pref:
                animal, breed, age, gender = pref
                
        
                if animal:
                    base_query += " AND pets.animal=%s"; params.append(animal)
                if breed:
                    base_query += " AND pets.breed=%s"; params.append(breed)
                if age:
                    base_query += " AND pets.age=%s"; params.append(age)
                if gender:
                    base_query += " AND pets.gender=%s"; params.append(gender)
                
                cursor.execute(base_query, tuple(params))
            else:
                cursor.execute(base_query)
        else:
            cursor.execute(base_query)

        rows = cursor.fetchall()

        formatted = []
        for row in rows:
            # row[6] is pets.status (1=Available, 2=Adopted, 3=Pending)
            status_text = {1: "Available", 2: "Adopted", 3: "Pending"}.get(row[6], "Unknown")
            formatted.append([row[0], row[1], row[2], row[3], row[4], row[5], status_text, row[7], row[8], row[9], row[10]])

        if formatted:
            print(tabulate(formatted, headers=["ID","Animal","Breed","Age","Gender","Vaccinated","Status","Adoption Type","Price","Donor Name","Donor Mobile"],tablefmt="grid"))
        else:
            print(" No pets available for adoption ")
    except (Exception, psycopg2.Error) as e:
        print(f"Error viewing pets: {e}")
    finally:
        cursor.close()
        conn.close()

def adopt_pet(adopter_id):
    conn = get_db_connection()
    if not conn:
        return

    cursor = conn.cursor()
    try:
        cursor.execute("""
            SELECT id, animal, breed, age, gender, colour, vaccinated, adoption_type, price
            FROM pets
            WHERE status = 1
        """)
        available_pets = cursor.fetchall()

        if not available_pets:
            print("\n No pets available for adoption right now.")
            return

        print("\n Available Pets for Adoption:")
        print(tabulate(
            available_pets,
            headers=["ID", "Animal", "Breed", "Age", "Gender", "Colour", "Vaccinated", "Type", "Price"], tablefmt="grid"))

        pet_id = input("\nEnter Pet ID to adopt: ")

        
        cursor.execute("""
            SELECT id, animal, breed, age, gender, vaccinated, adoption_type, price, status
            FROM pets WHERE id=%s
        """, (pet_id,))
        pet = cursor.fetchone()

        if not pet:
            print(" Pet not found.")
            return
        
        if pet[8] != 1: 
            print(" Sorry, this pet is already adopted or has a pending request.")
            return
        
        if pet[6] == 'Paid': 
            print(f" This is a Paid adoption. Price: ₹{pet[7]}")
            payment_method = input("Choose payment method (UPI or Cash): ").lower()

            if payment_method == 'upi':
                upi_id = input("Enter UPI ID: ")
                upi_pin = getpass("Enter UPI PIN: ")
                print(f" Payment of ₹{pet[7]} initiated to {upi_id}.")
                print(" UPI payment successful! Your request has been sent for admin approval.")
            elif payment_method == 'cash':
                print(" Payment received via Cash. Your request has been sent for admin approval.")
            else:
                print(" Invalid payment method. Adoption request will be cancelled.")
                return
        
        
        cursor.execute("""
            INSERT INTO adoptions (buyer_id, pet_id)
            VALUES (%s, %s)
        """, (adopter_id, pet_id))

        
        cursor.execute("UPDATE pets SET status=3 WHERE id=%s AND status=1", (pet_id,))
        
        if cursor.rowcount == 0:
            print(" Adoption failed. Pet might already be taken.")
            conn.rollback()
        else:
            print("\n Adoption request submitted for admin approval! Please wait for a response.")
            conn.commit()

    except (Exception, psycopg2.Error) as e:
        print(f"Error during adoption: {e}")
        conn.rollback()
    finally:
        cursor.close()
        conn.close()

def view_my_adoptions(adopter_id):
    conn = get_db_connection()
    if not conn:
        return
        
    cursor = conn.cursor()
    try:
        
        cursor.execute("""
            SELECT pets.id, pets.animal, pets.breed, pets.age, pets.gender, pets.price, adoptions.is_approved
            FROM adoptions
            JOIN pets ON adoptions.pet_id = pets.id
            WHERE adoptions.buyer_id=%s
        """, (adopter_id,))
        rows = cursor.fetchall()
        
        if rows:
            formatted_rows = []
            for row in rows:
    
                status = "Approved" if row[6] == 1 else "Pending"
                formatted_rows.append(list(row[:6]) + [status])
                
            print("\n Your Adopted Pets:")
            print(tabulate(formatted_rows, headers=["Pet ID", "Animal", "Breed", "Age", "Gender", "Price", "Status"],tablefmt="grid"))
        else:
            print("⚠ You haven’t adopted any pets yet.")
    except (Exception, psycopg2.Error) as e:
        print(f"Error viewing adoptions: {e}")
    finally:
        cursor.close()
        conn.close()

def update_profile(adopter_id):
    conn = get_db_connection()
    if not conn:
        return

    cursor = conn.cursor()
    try:
        print("\n--- Update Profile ---")
        print("1. Change Name")
        print("2. Change Mobile")
        print("3. Change Address")
        print("4. Change Password")
        choice = input("Choose: ")
        
        query = ""
        new_val = None

        if choice == "1":
            new_val = input("Enter new name: ")
            query = "UPDATE users SET name=%s WHERE id=%s"
        elif choice == "2":
            new_val = input("Enter new mobile: ")
            query = "UPDATE users SET mobile=%s WHERE id=%s"
        elif choice == "3":
            new_val = input("Enter new address: ")
            query = "UPDATE users SET address=%s WHERE id=%s"
        elif choice == "4":
            new_val = getpass("Enter new password: ")
            query = "UPDATE users SET password=%s WHERE id=%s"
        
        if query and new_val:
            cursor.execute(query, (new_val, adopter_id))
            conn.commit()
            print(" Profile updated successfully.")
        else:
            print(" No changes or invalid choice.")

    except (Exception, psycopg2.Error) as e:
        print(f"Error updating profile: {e}")
        conn.rollback()
    finally:
        cursor.close()
        conn.close()

def delete_profile(adopter_id):
    confirm = input("⚠ Are you sure you want to delete your profile? (yes/no): ")
    if confirm.lower() != "yes":
        return False

    conn = get_db_connection()
    if not conn:
        return False
        
    cursor = conn.cursor()
    try:

        cursor.execute("DELETE FROM users WHERE id=%s", (adopter_id,))
        conn.commit()
        print(" Profile deleted successfully. Logging out...")
        return True
    except (Exception, psycopg2.Error) as e:
        print(f"Error deleting profile: {e}")
        conn.rollback()
        return False
    finally:
        cursor.close()
        conn.close()

def set_preferences(adopter_id):
    conn = get_db_connection()
    if not conn:
        return
        
    cursor = conn.cursor()
    try:
        print("\n--- Set Adopter Preferences ---")
        animal = input("Preferred Animal (leave blank if any): ") or None
        breed = input("Preferred Breed (leave blank if any): ") or None
        age = input("Preferred Age (leave blank if any): ") or None
        gender = input("Preferred Gender (Male/Female, leave blank if any): ") or None


        base_query = """
            SELECT pets.id, pets.animal, pets.breed, pets.age, pets.gender, pets.vaccinated, pets.status, pets.adoption_type, pets.price, users.name, users.mobile
            FROM pets
            JOIN users ON pets.seller_id = users.id
            WHERE pets.status=1
        """
        params = []
        
        if animal:
            base_query += " AND pets.animal=%s"; params.append(animal)
        if breed:
            base_query += " AND pets.breed=%s"; params.append(breed)
        if age:
            base_query += " AND pets.age=%s"; params.append(age)
        if gender:
            base_query += " AND pets.gender=%s"; params.append(gender)
        
        cursor.execute(base_query, tuple(params))
        rows = cursor.fetchall()

        if rows:
            print("\n✅ Found matching pets based on your preferences:")
            formatted = []
            for row in rows:
                status_text = {1: "Available", 2: "Adopted", 3: "Pending"}.get(row[6], "Unknown")
                formatted.append([row[0], row[1], row[2], row[3], row[4], row[5], status_text, row[7], row[8], row[9], row[10]])
            print(tabulate(formatted, headers=["ID","Animal","Breed","Age","Gender","Vaccinated","Status","Adoption Type","Price","Donor Name","Donor Mobile"],tablefmt="grid"))
        else:
            print("\n⚠ No matching pets found with your specified preferences.")

        cursor.execute("""
            INSERT INTO adopter_preferences (adopter_id, animal, breed, age, gender)
            VALUES (%s, %s, %s, %s, %s)
            ON CONFLICT (adopter_id) DO UPDATE SET
                animal = EXCLUDED.animal,
                breed = EXCLUDED.breed,
                age = EXCLUDED.age,
                gender = EXCLUDED.gender
        """, (adopter_id, animal, breed, age, gender))
        
        conn.commit()
        print("\nPreferences updated successfully.")

    except (Exception, psycopg2.Error) as e:
        print(f"Error setting preferences: {e}")
        conn.rollback()
    finally:
        cursor.close()
        conn.close()

def adopter_dashboard(adopter_id):
    while True:
        print("\n--- Adopter Dashboard ---")
        print("1. View Available Pets")
        print("2. Set Preferences")
        print("3. Adopt Pet")
        print("4. View My Adoptions")
        print("5. Update Profile")
        print("6. Delete Profile")
        print("7. Logout")

        choice = input("Choose: ")
        if choice == "1":
            view_available_pets(adopter_id)
        elif choice == "2":
            set_preferences(adopter_id)
        elif choice == "3":
            adopt_pet(adopter_id)
        elif choice == "4":
            view_my_adoptions(adopter_id)
        elif choice == "5":
            update_profile(adopter_id)
        elif choice == "6":
            if delete_profile(adopter_id):
                break
        elif choice == "7":
            break

def adopter_auth_flow():
    print("\n--- Adoption Authentication ---")
    print("1. Sign Up")
    print("2. Sign In")
    print("3. Back to Main Menu")
    ch = input("Choose: ")

    if ch == "1":
        signup()
    elif ch == "2":
        adopter = login()
        if adopter:
            adopter_dashboard(adopter[0])  
    elif ch == "3":
        return

if __name__ == '__main__':

    while True:
        print("\n--- Main Menu ---")
        print("1. Adopter Flow")
        print("2. Exit")
        main_ch = input("Choose: ")
        if main_ch == "1":
            adopter_auth_flow()
        elif main_ch == "2":
            sys.exit(0)
        else:
            print("Invalid choice.")