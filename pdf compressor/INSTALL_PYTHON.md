# Installing Python on Windows

If you don't have Python installed on your Windows system, please follow these steps:

## Step 1: Download Python
1. Go to [python.org](https://www.python.org/downloads/)
2. Download the latest Python 3.x version for Windows
3. Choose "Windows installer (64-bit)" or "Windows installer (32-bit)" depending on your system

## Step 2: Install Python
1. Run the downloaded installer
2. **Important**: Check the box that says "Add Python to PATH" on the first screen
3. Click "Install Now"
4. Wait for the installation to complete

## Step 3: Verify Installation
1. Open Command Prompt (cmd)
2. Type `python --version` and press Enter
3. You should see your Python version (e.g., Python 3.x.x)

## Step 4: Install Dependencies and Run the Application
1. Navigate to the PDF compressor folder
2. Run the `start_server.bat` file by double-clicking it
3. The application will install required packages and start the server
4. Open your browser and go to `http://localhost:5000`

## Troubleshooting
- If you still get "python is not recognized", try restarting your command prompt or rebooting your computer
- If you have multiple Python versions, you might need to use `py` instead of `python` command
- Make sure Windows Defender or other security software is not blocking Python