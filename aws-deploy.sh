# AWS EC2 Deployment Script
# Run these commands on your EC2 instance after launching

# Update system
sudo apt update && sudo apt upgrade -y

# Install Docker
sudo apt install -y docker.io
sudo systemctl start docker
sudo systemctl enable docker
sudo usermod -aG docker ubuntu  # Replace 'ubuntu' with your user

# Install PostgreSQL
sudo apt install -y postgresql postgresql-contrib
sudo systemctl start postgresql
sudo systemctl enable postgresql

# Setup PostgreSQL database and user
sudo -u postgres psql -c "CREATE DATABASE system_db;"
sudo -u postgres psql -c "CREATE USER postgres WITH PASSWORD '1234';"
sudo -u postgres psql -c "GRANT ALL PRIVILEGES ON DATABASE system_db TO postgres;"

# Clone your repository (replace with your repo URL)
git clone https://github.com/yourusername/system-node.git
cd system-node

# Build and run Docker container
sudo docker build -t system-node .
sudo docker run -d -p 8000:8000 system-node

# Check if running
sudo docker ps

# Test locally on EC2
curl http://localhost:8000/

# For external access, ensure Security Group allows port 8000 from 0.0.0.0/0