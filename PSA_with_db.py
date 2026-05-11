import re
import hashlib
import mysql.connector
import random
import string

conn = mysql.connector.connect(
    host="localhost",
    user="root",
    password="YOUR_MYSQL_PASSWORD",
    database="password_analyzer"
)

cursor = conn.cursor()

def generate_password():

    characters = (
        string.ascii_letters +
        string.digits +
        "@#$%^&*!"
    )

    strong_password = "".join(
        random.choice(characters)
        for i in range(12)
    )

    return strong_password

password = input("Enter Your Password: ")

score = 0

print("\n----- PASSWORD ANALYSIS -----\n")

if len(password) >= 8:
    score += 1
    print("✔ Good Password Length")
else:
    print("✘ Password Too Short")


if re.search(r"[A-Z]", password):
    score += 1
    print("✔ Uppercase Letter Found")
else:
    print("✘ No Uppercase Letter")

if re.search(r"[a-z]", password):
    score += 1
    print("✔ Lowercase Letter Found")
else:
    print("✘ No Lowercase Letter")

if re.search(r"[0-9]", password):
    score += 1
    print("✔ Number Found")
else:
    print("✘ No Number")

if re.search(r"[@#$%^&*!]", password):
    score += 1
    print("✔ Special Character Found")
else:
    print("✘ No Special Character")

try:

    with open("common_passwords.txt", "r", encoding="utf-8") as file:
        common_passwords = file.read().splitlines()

    if password in common_passwords:
        print("⚠ WARNING: Common Password Detected")
        score -= 1

except FileNotFoundError:
    print("common_passwords.txt file not found")


print("\n----- RESULT -----\n")

print("Password Score:", score, "/ 5")

if score <= 2:
    print("WEAK PASSWORD")
    crack_time = "Few Seconds"

elif score <= 4:
    print("MEDIUM PASSWORD")
    crack_time = "Few Days"

else:
    print("STRONG PASSWORD")
    crack_time = "Hundreds of Years"

print("Estimated Crack Time:", crack_time)

hashed_password = hashlib.sha256(
    password.encode()
).hexdigest()

print("\nSHA-256 HASH:")
print(hashed_password)

query = """
SELECT hash_value
FROM passwords
ORDER BY id DESC
LIMIT 5
"""

cursor.execute(query)

last_5_passwords = cursor.fetchall()

last_5_hashes = [item[0] for item in last_5_passwords]

if hashed_password in last_5_hashes:

    print("\n⚠ Cannot Use Last 5 Passwords Again")

else:

    insert_query = """
    INSERT INTO passwords(hash_value)
    VALUES(%s)
    """
    cursor.execute(insert_query, (hashed_password,))

    conn.commit()

    print("\n✔ Password Saved Securely")

if score == 5:

    print("\nYour Password is Already Strong")
    print("No Suggestion Needed")

else:

    print("\nSuggested Strong Password:")
    print(generate_password())

cursor.close()
conn.close()