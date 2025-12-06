from pymongo import MongoClient
import hashlib

# Connect to MongoDB
client = MongoClient("mongodb://localhost:27017/")
owner_db = client['Owner']
OwnerId = owner_db['ID']

# Ask for input
email = input("Enter your email: ")
password = input("Enter your password: ")

# Convert password to hash (SHA256)
hashed_password = hashlib.sha256(password.encode()).hexdigest()

# Store in MongoDB
data = {
    "email": email,
    "password": hashed_password
}

OwnerId.insert_one(data)

print("Data saved successfully!")
