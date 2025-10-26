# MongoDB Setup Guide

This guide will help you set up MongoDB for the AI-Powered Career Path Advisor project.

## Prerequisites

- Python 3.8+
- pip
- MongoDB (local installation or cloud instance)

## Option 1: Local MongoDB Installation

### Windows

1. **Download MongoDB Community Server**

   - Go to [MongoDB Download Center](https://www.mongodb.com/try/download/community)
   - Select "Windows" and download the MSI installer
   - Run the installer and follow the setup wizard

2. **Start MongoDB Service**

   ```bash
   # MongoDB should start automatically as a Windows service
   # To check status, open Services app and look for "MongoDB"
   ```

3. **Install MongoDB Compass (Optional)**
   - Download MongoDB Compass for GUI management
   - Connect to `mongodb://localhost:27017`

### macOS

1. **Using Homebrew**

   ```bash
   brew tap mongodb/brew
   brew install mongodb-community
   ```

2. **Start MongoDB Service**

   ```bash
   brew services start mongodb/brew/mongodb-community
   ```

3. **Check Status**
   ```bash
   brew services list | grep mongodb
   ```

### Linux (Ubuntu/Debian)

1. **Import MongoDB GPG Key**

   ```bash
   wget -qO - https://www.mongodb.org/static/pgp/server-6.0.asc | sudo apt-key add -
   ```

2. **Add MongoDB Repository**

   ```bash
   echo "deb [ arch=amd64,arm64 ] https://repo.mongodb.org/apt/ubuntu focal/mongodb-org/6.0 multiverse" | sudo tee /etc/apt/sources.list.d/mongodb-org-6.0.list
   ```

3. **Install MongoDB**

   ```bash
   sudo apt-get update
   sudo apt-get install -y mongodb-org
   ```

4. **Start MongoDB Service**
   ```bash
   sudo systemctl start mongod
   sudo systemctl enable mongod
   ```

## Option 2: MongoDB Atlas (Cloud)

1. **Create MongoDB Atlas Account**

   - Go to [MongoDB Atlas](https://www.mongodb.com/atlas)
   - Sign up for a free account

2. **Create a Cluster**

   - Choose "Free" tier (M0)
   - Select cloud provider and region
   - Click "Create"

3. **Set Up Database Access**

   - Go to "Database Access" → "Add New Database User"
   - Create username/password
   - Select "Read and write to any database"

4. **Set Up Network Access**

   - Go to "Network Access" → "Add IP Address"
   - Add your IP or use "0.0.0.0/0" for all IPs

5. **Get Connection String**
   - Click "Connect" on your cluster
   - Choose "Connect your application"
   - Copy the connection string

## Configuration

1. **Update Environment Variables**

   ```bash
   # Copy .env.example to .env
   cp .env.example .env
   ```

2. **Edit .env file**

   ```bash
   # For local MongoDB
   MONGODB_URI=mongodb://localhost:27017/career_advisor
   MONGODB_DB=career_advisor

   # For MongoDB Atlas
   MONGODB_URI=mongodb+srv://username:password@cluster.mongodb.net/career_advisor
   MONGODB_DB=career_advisor
   ```

## Testing Connection

1. **Start the Application**

   ```bash
   python src/app.py
   ```

2. **Check Logs**
   - Look for "MongoDB connection established successfully"
   - If you see connection errors, check your MongoDB service and connection string

## Data Seeding

1. **Run the MongoDB Seeding Script**

   ```bash
   python src/scripts/seed_mongodb.py
   ```

2. **Verify Data**
   - Check MongoDB Compass or mongo shell
   - You should see collections: `users`, `profiles`, `careers`, `learning_resources`, `job_trends`, `assessments`

## Troubleshooting

### Common Issues

1. **Connection Refused**

   - Ensure MongoDB service is running
   - Check if port 27017 is available
   - Verify firewall settings

2. **Authentication Failed**

   - Check username/password in connection string
   - Ensure user has proper permissions

3. **Network Timeout**
   - Check internet connection (for Atlas)
   - Verify IP whitelist (for Atlas)
   - Check network firewall settings

### Useful Commands

```bash
# Check MongoDB status (Linux/macOS)
sudo systemctl status mongod

# Start MongoDB manually (Linux/macOS)
sudo systemctl start mongod

# Connect to MongoDB shell
mongosh

# List databases
show dbs

# Use career_advisor database
use career_advisor

# Show collections
show collections

# Check document count
db.users.countDocuments()
```

## Performance Tips

1. **Indexes**: The application automatically creates indexes for better performance
2. **Connection Pooling**: PyMongo handles connection pooling automatically
3. **Monitoring**: Use MongoDB Compass or Atlas monitoring for performance insights

## Security Considerations

1. **Local Development**: Use default settings for local development
2. **Production**:
   - Enable authentication
   - Use strong passwords
   - Restrict network access
   - Enable SSL/TLS
   - Regular backups

## Next Steps

After setting up MongoDB:

1. ✅ Run the seeding script
2. ✅ Test the application
3. ✅ Explore the API endpoints
4. ✅ Check the web interface

For more information, refer to:

- [MongoDB Documentation](https://docs.mongodb.com/)
- [PyMongo Documentation](https://pymongo.readthedocs.io/)
- [MongoDB Atlas Documentation](https://docs.atlas.mongodb.com/)
