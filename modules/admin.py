import psycopg2
from tabulate import tabulate
import datetime
import sys 


DB_CONFIG = {
    "dbname": "Pet_adoptiondb",
    "user": "postgres",
    "password": "195518",
    "host": "localhost",
    "port": "5432"
}


def generate_certificate(adopter_name, pet_animal, adoption_date, file_name):
    """
    Simulates generating an adoption certificate, adapted for admin logic.
    """
    print(f"\n[CERTIFICATE GENERATION STUB]")
    print(f"Certificate for Pet: {pet_animal} issued to {adopter_name}.")
    print(f"Adoption Date: {adoption_date}")
    print(f"File: {file_name}")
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

def login():
    
    username = input("Username: ")
    password = input("Password: ")
    
    if username == "admin123" and password == "admin123":
        print(" Admin login successful")
        return True
    else:
        print(" Invalid credentials")
        return None

def view_all_users():
    conn = get_db_connection()
    if not conn: return
        
    cursor = conn.cursor()
    try:
        cursor.execute("SELECT id,name,email,mobile,role FROM users")
        rows = cursor.fetchall()

        if rows:
            print("\n All Users:")
            print(tabulate(rows, headers=["ID","Name","Email","Mobile","Role"],tablefmt="grid"))
        else:
            print(" No users found.")
    except (Exception, psycopg2.Error) as e:
        print(f"Error viewing users: {e}")
    finally:
        cursor.close()
        conn.close()

def delete_user():
    conn = get_db_connection()
    if not conn: return

    cursor = conn.cursor()
    try:
        cursor.execute("SELECT id, name, email, mobile, role FROM users")
        rows = cursor.fetchall()

        if not rows:
            print("\n No users found in the system.")
            return

        print("\n Registered Users:")
        print(tabulate(
            rows,
            headers=["ID", "Name", "Email", "Mobile", "Role"],tablefmt="grid"))

        user_id = input("\nEnter User ID to delete: ")
        
        cursor.execute("DELETE FROM users WHERE id=%s", (user_id,))
        conn.commit()

        if cursor.rowcount:
            print(" User deleted successfully")
        else:
            print(" User not found")
            
    except (Exception, psycopg2.Error) as e:
        print(f"Error deleting user: {e}")
        conn.rollback()
    finally:
        cursor.close()
        conn.close()

def view_all_pets():
    conn = get_db_connection()
    if not conn: return
        
    cursor = conn.cursor()
    try:
        cursor.execute("""
            SELECT pets.id, pets.animal, pets.breed, pets.age, pets.gender, pets.colour, pets.vaccinated, pets.status, pets.adoption_type, pets.price, users.name, users.mobile
            FROM pets
            JOIN users ON pets.seller_id = users.id
        """)
        rows = cursor.fetchall()

        formatted = []
        for row in rows:
            
            status_text = {1: "Available", 2: "Adopted", 3: "Pending"}.get(row[7], "Unknown")
            formatted.append([
                row[0],row[1],row[2],row[3],row[4],row[5],row[6],status_text,row[8],row[9],row[10],row[11]
            ])

        if formatted:
            print("\n All Pets:")
            print(tabulate(formatted, headers=[
                "ID","Animal","Breed","Age","Gender","Colour","Vaccinated","Status","Adoption Type","Price","Donor Name","Donor Mobile"],tablefmt="grid"))
        else:
            print(" No pets listed.")
    except (Exception, psycopg2.Error) as e:
        print(f"Error viewing pets: {e}")
    finally:
        cursor.close()
        conn.close()

def delete_pet():
    conn = get_db_connection()
    if not conn: return
        
    cursor = conn.cursor()
    try:
        cursor.execute("""
            SELECT id, animal, breed, age, gender, colour, status, price
            FROM pets
        """)
        rows = cursor.fetchall()

        if not rows:
            print("\n No pets available in the system.")
            return

        formatted = []
        for row in rows:
            
            status = {1: "Available", 2: "Adopted", 3: "Pending"}.get(row[6], "Unknown")
            formatted.append([
                row[0], row[1], row[2], row[3], row[4], row[5], status, row[7]
            ])

        print("\n🐾 Pets in the System:")
        print(tabulate(
            formatted,
            headers=["ID", "Animal", "Breed", "Age", "Gender", "Colour", "Status", "Price"],tablefmt="grid"))

        pet_id = input("\nEnter Pet ID to delete: ")

        cursor.execute("DELETE FROM pets WHERE id=%s", (pet_id,))
        conn.commit()

        if cursor.rowcount:
            print(" Pet deleted successfully")
        else:
            print(" Pet not found")
            
    except (Exception, psycopg2.Error) as e:
        print(f"Error deleting pet: {e}")
        conn.rollback()
    finally:
        cursor.close()
        conn.close()

def view_all_adoptions():
    conn = get_db_connection()
    if not conn: return
        
    cursor = conn.cursor()
    try:
        
        cursor.execute("""
            SELECT 
                adoptions.id, 
                u.name AS adopter_name, 
                p.animal, 
                p.breed, 
                adoptions.adoption_date, 
                adoptions.is_approved
            FROM adoptions
            JOIN users u ON adoptions.buyer_id = u.id 
            JOIN pets p ON adoptions.pet_id = p.id
        """)
        rows = cursor.fetchall()

        if rows:
            formatted_rows = []
            for row in rows:
                
                status = "Approved" if row[5] == 1 else "Pending"
                formatted_rows.append(list(row[:5]) + [status])
                
            print("\n All Adoptions:")
            print(tabulate(formatted_rows, headers=["Adoption ID","Adopter Name","Animal","Breed","Adoption Date", "Status"],tablefmt="grid"))
        else:
            print(" No adoptions yet.")
            
    except (Exception, psycopg2.Error) as e:
        print(f"Error viewing adoptions: {e}")
    finally:
        cursor.close()
        conn.close()

def view_system_report():
    conn = get_db_connection()
    if not conn: return
        
    cursor = conn.cursor()
    try:
        cursor.execute("SELECT COUNT(*) FROM users")
        total_users = cursor.fetchone()[0]

        cursor.execute("SELECT COUNT(*) FROM pets")
        total_pets = cursor.fetchone()[0]

        cursor.execute("SELECT COUNT(*) FROM adoptions")
        total_adoptions = cursor.fetchone()[0]

        cursor.execute("SELECT COUNT(*) FROM adopter_preferences")
        total_prefs = cursor.fetchone()[0]

        print("\n System Report:")
        print(tabulate([
            ["Total Users", total_users],
            ["Total Pets", total_pets],
            ["Total Adoptions", total_adoptions],
            ["Total Adopter Preferences", total_prefs]
        ], headers=["Metric","Count"], tablefmt="grid"))
        
    except (Exception, psycopg2.Error) as e:
        print(f"Error generating report: {e}")
    finally:
        cursor.close()
        conn.close()

def view_adopter_preferences():
    conn = get_db_connection()
    if not conn: return
        
    cursor = conn.cursor()
    try:
        cursor.execute("""
            SELECT ap.id, u.name, ap.animal, ap.breed, ap.age, ap.gender
            FROM adopter_preferences ap
            JOIN users u ON ap.adopter_id = u.id
        """)
        rows = cursor.fetchall()

        if rows:
            print("\n Adopters Preferences:")
            print(tabulate(
                rows,
                headers=["ID", "Adopter Name", "Animal", "Breed", "Age", "Gender"],tablefmt="grid"))
        else:
            print(" No adopter preferences found.")
            
    except (Exception, psycopg2.Error) as e:
        print(f"Error viewing preferences: {e}")
    finally:
        cursor.close()
        conn.close()
        
def manage_adoption_requests():
    conn = get_db_connection()
    if not conn: return
        
    cursor = conn.cursor()
    try:
        #
        cursor.execute("""
            SELECT 
                adoptions.id, 
                users.name, 
                pets.animal, 
                pets.breed, 
                pets.age,
                pets.price,
                adoptions.adoption_date,
                adoptions.pet_id,
                adoptions.buyer_id
            FROM adoptions
            JOIN users ON adoptions.buyer_id = users.id 
            JOIN pets ON adoptions.pet_id = pets.id
            WHERE adoptions.is_approved = 0
        """)
        pending_requests_details = cursor.fetchall()
        
        if not pending_requests_details:
            print("\n No pending adoption requests.")
            return

        
        pending_requests_display = [row[:7] for row in pending_requests_details]
        
        print("\n--- Pending Adoption Requests ---")
        print(tabulate(
            pending_requests_display,
            headers=["Request ID", "Adopter Name", "Pet Animal", "Breed", "Age", "Price", "Date"], tablefmt="grid"))

        req_id = int(input("Enter Request ID to manage: "))
        action = input("Approve (A) or Reject (R) request?: ").upper()
        
        
        req_details = next((r for r in pending_requests_details if r[0] == req_id), None)
        
        if not req_details:
            print(" Invalid request ID.")
            return
            
        _, adopter_name, pet_animal, _, _, _, _, pet_id, adopter_id = req_details
        
        if action == 'A':
            
            cursor.execute("UPDATE adoptions SET is_approved=1, adoption_date=%s WHERE id=%s", (datetime.datetime.now(), req_id))
            
            cursor.execute("UPDATE pets SET status=2 WHERE id=%s", (pet_id,))
            
            adoption_date_str = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")

            file_name = f"certificate_{adopter_id}_{pet_id}.pdf"
            generate_certificate(adopter_name, pet_animal, adoption_date_str, file_name)
            
            print(" Adoption request approved and certificate generated!")

        elif action == 'R':
            
            cursor.execute("UPDATE pets SET status=1 WHERE id=%s", (pet_id,))
            
            
            print(" Adoption request rejected. Pet status reverted to Available.")
        else:
            print(" Invalid action.")

        conn.commit()
    except ValueError:
        print(" Invalid input. Please enter a number.")
        conn.rollback()
    except (Exception, psycopg2.Error) as e:
        print(f"Error managing adoption requests: {e}")
        conn.rollback()
    finally:
        cursor.close()
        conn.close()

def admin_dashboard():
    while True:
        print("\n--- Admin Dashboard ---")
        print("1. View All Users")
        print("2. Delete User")
        print("3. View All Pets")
        print("4. Delete Pet")
        print("5. View All Adoptions")
        print("6. View System Report")
        print("7. View Adopters Preferences")
        print("8. Manage Adoption Requests")
        print("9. Logout")
        ch = input("Choose: ")
        
        if ch == "1":
            view_all_users()
        elif ch == "2":
            delete_user()
        elif ch == "3":
            view_all_pets()
        elif ch == "4":
            delete_pet()
        elif ch == "5":
            view_all_adoptions()
        elif ch == "6":
            view_system_report()
        elif ch == "7":
            view_adopter_preferences()
        elif ch == "8":
            manage_adoption_requests()
        elif ch == "9":
            print(" Logging out...")
            break
        else:
            print(" Invalid choice.")

def admin_auth_flow():
    is_authenticated = login()
    if is_authenticated:
        admin_dashboard()

if __name__ == '__main__':
    
    while True:
        print("\n--- Main Menu ---")
        print("1. Admin Flow")
        print("2. Exit")
        main_ch = input("Choose: ")
        if main_ch == "1":
            admin_auth_flow()
        elif main_ch == "2":
            sys.exit(0)
        else:
            print("Invalid choice.")