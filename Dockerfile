# Use an official Python runtime as a parent image
FROM python:3.11-slim

# Set the working directory in the container
WORKDIR /app

# Copy the requirements file and install dependencies
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy the rest of the application code
COPY . .

# Set up environment variables for Pygame display
# This is necessary to forward the GUI from the container to the host
ENV DISPLAY=:0

# Command to run the game
CMD ["python", "main.py"]
