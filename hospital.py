import mysql.connector

db = mysql.connector.connect(
    host="localhost",
    user="",
    password="",
    database=""
)
cursor=db.cursor()

# Add patient
def add_patient(name, age, gender, disease):
    sql = "INSERT INTO Patient (Patient_Name, Age, Gender, Disease, Admn_Date) VALUES (%s, %s, %s, %s,CURDATE())"
    values = (name, age, gender, disease)
    cursor.execute(sql, values)
    db.commit()
    print("✅ Patient added successfully!")

# Update patient
def update_patient(patient_id, disease):
    sql = "UPDATE Patient SET Disease=%s WHERE Patient_ID=%s"
    cursor.execute(sql, (disease, patient_id))
    db.commit()
    print("✅ Patient updated successfully!")

# Delete patient
def delete_patient(patient_id):
    sql = "DELETE FROM Patient WHERE Patient_ID=%s"
    cursor.execute(sql, (patient_id))
    #cursor.execute("ALTER TABLE Patient AUTO_INCREMENT = 1")
    db.commit()
    print("✅ Patient deleted successfully!")

# Add doctor
def add_doctor(name, spec):
    sql = "INSERT INTO Doctor (Doctor_Name, Specialization) VALUES (%s, %s)"
    values = (name, spec)
    cursor.execute(sql, values)
    db.commit()
    print("✅ Doctor added successfully!")

# Billing
def generate_bill(patient_id, amount, status="Unpaid"):
    sql = "INSERT INTO Billing (Patient_ID, Amount, Payment_Status) VALUES (%s, %s, %s)"
    cursor.execute(sql, (patient_id, amount, status))
    db.commit()
    print("✅ Bill generated successfully!")

# Update bill status
def update_bill(bill_id, status):
    sql = "UPDATE Billing SET Payment_Status=%s WHERE Bill_ID=%s"
    cursor.execute(sql, (status, bill_id))
    db.commit()
    print("✅ Bill updated successfully!")

# Patients admitted per month
def patients_per_month():
    sql = """
    SELECT MONTH(Admission_Date) AS Month, COUNT(*) 
    FROM Patient 
    GROUP BY MONTH(Admission_Date)
    """
    cursor.execute(sql)
    for row in cursor.fetchall():
        print("Month:", row[0], "| Patients:", row[1])

# Most visited doctor
def most_visited_doctor():
    sql = """
    SELECT d.Doctor_Name, COUNT(a.Appointment_ID) AS Total_Appointments
    FROM Appointment a
    JOIN Doctor d ON a.Doctor_ID = d.Doctor_ID
    GROUP BY d.Doctor_Name
    ORDER BY Total_Appointments DESC
    LIMIT 1
    """
    cursor.execute(sql)
    result = cursor.fetchone()
    if result:
        print("Most visited doctor:", result[0], "| Appointments:", result[1])
    else:
        print("No appointments found.")

# Pending bills
def pending_bills():
    sql = "SELECT * FROM Billing WHERE Payment_Status='Unpaid'"
    cursor.execute(sql)
    for row in cursor.fetchall():
        print(row)


# Add Staff (Doctor/Nurse/Receptionist etc.)
def add_staff(name, role, specialization, shift, contact):
    sql = "INSERT INTO Staff (Name, Role, Specialization, Shift, Contact) VALUES (%s, %s, %s, %s, %s)"
    cursor.execute(sql, (name, role, specialization, shift, contact))
    db.commit()
    print("✅ Staff added successfully!")

# Book Appointment with conflict check
def book_appointment(patient_id, doctor_id, date, time):
    # Check for conflict
    sql = """SELECT * FROM Appointment 
             WHERE StaffID=%s AND AppointmentDate=%s AND AppointmentTime=%s"""
    cursor.execute(sql, (doctor_id, date, time))
    if cursor.fetchone():
        print("⚠️ Doctor already has an appointment at this time!")
        return

    # Book new appointment
    sql = "INSERT INTO Appointment (PatientID, StaffID, AppointmentDate, AppointmentTime) VALUES (%s, %s, %s, %s)"
    cursor.execute(sql, (patient_id, doctor_id, date, time))
    db.commit()
    print("✅ Appointment booked successfully!")

# Update Appointment Status
def update_appointment_status(appointment_id, status):
    sql = "UPDATE Appointment SET Status=%s WHERE AppointmentID=%s"
    cursor.execute(sql, (status, appointment_id))
    db.commit()
    print("✅ Appointment status updated!")

# Add Medicine
def add_medicine(name, stock, price, expiry):
    sql = "INSERT INTO Medicine (Name, Stock, Price, ExpiryDate) VALUES (%s, %s, %s, %s)"
    cursor.execute(sql, (name, stock, price, expiry))
    db.commit()
    print("✅ Medicine added successfully!")

# Sell Medicine to Patient
def sell_medicine(patient_id, medicine_id, quantity):
    # Check stock
    cursor.execute("SELECT Stock, Price FROM Medicine WHERE MedicineID=%s", (medicine_id,))
    result = cursor.fetchone()
    if not result:
        print("⚠️ Medicine not found!")
        return
    stock, price = result
    if stock < quantity:
        print("⚠️ Not enough stock available!")
        return
    
    # Record sale
    sql = "INSERT INTO PharmacySales (PatientID, MedicineID, Quantity, SaleDate) VALUES (%s, %s, %s, CURDATE())"
    cursor.execute(sql, (patient_id, medicine_id, quantity))
    
    # Update stock
    cursor.execute("UPDATE Medicine SET Stock = Stock - %s WHERE MedicineID=%s", (quantity, medicine_id))
    db.commit()
    print("✅ Medicine sold successfully! Total Cost:", price * quantity)

# Low Stock Alert
def low_stock_alert():
    sql = "SELECT Name, Stock FROM Medicine WHERE Stock < 10"
    cursor.execute(sql)
    print("⚠️ Low Stock Medicines:")
    for row in cursor.fetchall():
        print(row)

# Doctor with maximum appointments
def busiest_doctor():
    sql = """
    SELECT s.Name, COUNT(a.AppointmentID) AS Total_Appointments
    FROM Appointment a
    JOIN Staff s ON a.StaffID = s.StaffID
    WHERE s.Role='Doctor'
    GROUP BY s.Name
    ORDER BY Total_Appointments DESC
    LIMIT 1
    """
    cursor.execute(sql)
    result = cursor.fetchone()
    if result:
        print("👨‍⚕️ Busiest Doctor:", result[0], "| Appointments:", result[1])
    else:
        print("No appointments found.")


# Function to display all patients
def view_patients():
    cursor.execute("SELECT * FROM Patient")
    for row in cursor.fetchall():
        print(row)

# Function to display all doctors
def view_doctors():
    cursor.execute("SELECT * FROM Doctor")
    for row in cursor.fetchall():
        print(row)


while True:
    print("\n📌 Hospital Management Menu")
    print("1. Add Patient")
    print("2. Update Patient Disease")
    print("3. Delete Patient")
    print("4. Add Staff (Doctor/Nurse/etc.)")
    print("5. View Patients")
    print("6. View Doctors")
    print("0. Exit")

    choice = input("Enter your choice: ")

    if choice == "1":
        name = input("Enter patient name: ")
        age = int(input("Enter age: "))
        gender = input("Enter gender: ")
        disease = input("Enter disease: ")
        add_patient(name, age, gender, disease)

    elif choice == "2":
        pid = int(input("Enter patient ID: "))
        disease = input("Enter new disease: ")
        update_patient(pid, disease)

    elif choice == "3":
        pid = int(input("Enter patient ID to delete: "))
        delete_patient(pid)

    elif choice == "4":
        name = input("Enter staff name: ")
        role = input("Enter role (Doctor/Nurse/Receptionist): ")
        specialization = input("Enter specialization (if any): ")
        shift = input("Enter shift (Morning/Evening): ")
        contact = input("Enter contact number: ")
        add_staff(name, role, specialization, shift, contact)
        if(role=="Doctor"):
            add_doctor(name,specialization)

    elif choice == "5":
        view_patients()

    elif choice == "6":
        view_doctors()

    elif choice == "0":
        print("👋 Exiting system. Goodbye!")
        break

    else:
        print("❌ Invalid choice, try again.")

# Example usage
#delete_patient([0])
#add_patient("John Doe", 35, "Male", "Flu")
#view_patients()

#add_doctor("Linto Jomon","Cardiologist","YES")
#view_doctors()

#Appointment Booking
def book_appointment(patient_id, doctor_id, date):
    sql = "INSERT INTO Appointment (Patient_ID, Doctor_ID, Appointment_Date) VALUES (%s, %s, %s)"
    cursor.execute(sql, (patient_id, doctor_id, date))
    db.commit()
    print("✅ Appointment booked successfully!")
