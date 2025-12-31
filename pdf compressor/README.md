# PDF Compressor

A web application that allows users to compress, split, and join PDF files with a user-friendly interface.

## Features

- **PDF Compression**: Compress PDF files with three different compression levels (Low, Medium, High)
- **PDF Splitting**: Split PDFs by specific pages or page ranges
- **PDF Joining**: Combine multiple PDF files into a single file
- **User Authentication**: Sign up and sign in functionality with session management
- **Responsive UI**: Clean, tabbed interface for easy navigation

## Project Structure

```
pdf-compressor/
│
├── frontend/
│   ├── index.html
│   ├── styles.css
│   └── script.js
│
├── backend/
│   ├── server.py
│   ├── fresh_auth.py
│   ├── requirements.txt
│   ├── schema.sql
│   └── start_server.bat
│
├── .gitignore
└── README.md
```

## Installation

1. Clone the repository
2. Install Python dependencies:
   ```
   pip install -r backend/requirements.txt
   ```
3. Run the server:
   ```
   python backend/server.py
   ```
   Or run the batch file (Windows):
   ```
   backend/start_server.bat
   ```

## Usage

1. Open your browser and go to `http://localhost:5000`
2. Sign up for an account or sign in if you already have one
3. Use the tabs to switch between Compress, Split, and Join functionality
4. Upload your PDF files and follow the instructions for each feature

## Technologies Used

- **Backend**: Python Flask
- **Frontend**: HTML, CSS, JavaScript
- **Database**: SQLite for user authentication
- **PDF Processing**: PyPDF2

## License

This project is open source and available under the MIT License.