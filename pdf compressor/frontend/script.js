// Check user session on page load
window.addEventListener('load', function() {
    checkUserSession();
    initializeTabs();
});

// Auto logout when tab is closed
window.addEventListener('beforeunload', function() {
    const sessionToken = localStorage.getItem('sessionToken');
    if (sessionToken) {
        // Attempt to logout from server when tab is closed
        navigator.sendBeacon('/auth/logout', JSON.stringify({
            session_token: sessionToken
        }));
        
        // Clear local session
        localStorage.removeItem('sessionToken');
    }
});

// Initialize tab functionality
function initializeTabs() {
    const tabBtns = document.querySelectorAll('.tab-btn');
    const tabContents = document.querySelectorAll('.tab-content');
    
    tabBtns.forEach(btn => {
        btn.addEventListener('click', () => {
            const tabId = btn.getAttribute('data-tab');
            
            // Remove active class from all buttons and contents
            tabBtns.forEach(b => b.classList.remove('active'));
            tabContents.forEach(c => c.classList.remove('active'));
            
            // Add active class to clicked button and corresponding content
            btn.classList.add('active');
            document.getElementById(`${tabId}-tab`).classList.add('active');
            
            // Reset any active processes in other tabs
            resetTabStates();
        });
    });
}

function resetTabStates() {
    // Reset file inputs and UI states for all tabs
    document.getElementById('fileInfo').style.display = 'none';
    document.getElementById('compressionOptions').style.display = 'none';
    document.getElementById('progressSection').style.display = 'none';
    document.getElementById('resultSection').style.display = 'none';
    
    document.getElementById('splitOptions').style.display = 'none';
    document.getElementById('joinOptions').style.display = 'none';
}

function checkUserSession() {
    // Check if user is logged in by checking for session token in localStorage
    const sessionToken = localStorage.getItem('sessionToken');
    
    if (sessionToken) {
        // If we have a session token, verify it with the server
        fetch('/auth/verify', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify({
                session_token: sessionToken
            })
        })
        .then(response => response.json())
        .then(data => {
            if (data.success && data.user) {
                // User is logged in, show username and logout link only
                document.getElementById('username-display').textContent = data.user.username;
                document.getElementById('username-display').style.display = 'inline';
                document.getElementById('auth-links').style.display = 'none';
                document.getElementById('logout-link').style.display = 'inline';
            } else {
                // Session is invalid, clear it
                localStorage.removeItem('sessionToken');
                document.getElementById('auth-links').href = '/auth';
                document.getElementById('auth-links').textContent = 'Sign In';
                document.getElementById('auth-links').style.display = 'inline';
                document.getElementById('username-display').style.display = 'none';
                document.getElementById('logout-link').style.display = 'none';
            }
        })
        .catch(error => {
            console.error('Error verifying session:', error);
            localStorage.removeItem('sessionToken');
            document.getElementById('auth-links').href = '/auth';
            document.getElementById('auth-links').textContent = 'Sign In';
        });
    } else {
        // No session token, show sign in link
        document.getElementById('auth-links').href = '/auth';
        document.getElementById('auth-links').textContent = 'Sign In';
        document.getElementById('auth-links').style.display = 'inline';
        document.getElementById('username-display').style.display = 'none';
        document.getElementById('logout-link').style.display = 'none';
    }
}

function logout() {
    const sessionToken = localStorage.getItem('sessionToken');
    
    if (sessionToken) {
        fetch('/auth/logout', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify({
                session_token: sessionToken
            })
        })
        .then(response => response.json())
        .then(data => {
            // Clear session token from localStorage
            localStorage.removeItem('sessionToken');
            
            // Update UI
            document.getElementById('username-display').style.display = 'none';
            document.getElementById('auth-links').href = '/auth';
            document.getElementById('auth-links').textContent = 'Sign In';
            document.getElementById('auth-links').style.display = 'inline';
            document.getElementById('logout-link').style.display = 'none';
            
            // Redirect to home page
            window.location.href = '/';
        })
        .catch(error => {
            console.error('Error logging out:', error);
            // Even if logout fails, clear local session
            localStorage.removeItem('sessionToken');
            window.location.href = '/';
        });
    }
}

document.addEventListener('DOMContentLoaded', function() {
    const uploadArea = document.getElementById('uploadArea');
    const fileInput = document.getElementById('fileInput');
    const browseBtn = document.getElementById('browseBtn');
    const fileInfo = document.getElementById('fileInfo');
    const fileName = document.getElementById('fileName');
    const fileSize = document.getElementById('fileSize');
    const compressionOptions = document.getElementById('compressionOptions');
    const compressBtn = document.getElementById('compressBtn');
    const progressSection = document.getElementById('progressSection');
    const progressFill = document.getElementById('progressFill');
    const progressText = document.getElementById('progressText');
    const resultSection = document.getElementById('resultSection');
    const originalSize = document.getElementById('originalSize');
    const compressedSize = document.getElementById('compressedSize');
    const reduction = document.getElementById('reduction');
    const downloadLink = document.getElementById('downloadLink');
    
    let selectedFile = null;
    
    // Event listeners for file selection
    browseBtn.addEventListener('click', () => {
        fileInput.click();
    });
    
    fileInput.addEventListener('change', handleFileSelect);
    
    uploadArea.addEventListener('dragover', (e) => {
        e.preventDefault();
        uploadArea.classList.add('dragover');
    });
    
    uploadArea.addEventListener('dragleave', () => {
        uploadArea.classList.remove('dragover');
    });
    
    uploadArea.addEventListener('drop', (e) => {
        e.preventDefault();
        uploadArea.classList.remove('dragover');
        
        if (e.dataTransfer.files.length) {
            fileInput.files = e.dataTransfer.files;
            handleFileSelect();
        }
    });
    
    compressBtn.addEventListener('click', compressFile);
    
    // Split tab functionality
    const splitBrowseBtn = document.getElementById('splitBrowseBtn');
    const splitFileInput = document.getElementById('splitFileInput');
    const splitUploadArea = document.getElementById('splitUploadArea');
    const splitBtn = document.getElementById('splitBtn');
    const splitMethod = document.getElementById('splitMethod');
    const pageInput = document.getElementById('pageInput');
    const rangeInput = document.getElementById('rangeInput');
    
    splitBrowseBtn.addEventListener('click', () => {
        splitFileInput.click();
    });
    
    splitFileInput.addEventListener('change', handleSplitFileSelect);
    
    splitUploadArea.addEventListener('dragover', (e) => {
        e.preventDefault();
        splitUploadArea.classList.add('dragover');
    });
    
    splitUploadArea.addEventListener('dragleave', () => {
        splitUploadArea.classList.remove('dragover');
    });
    
    splitUploadArea.addEventListener('drop', (e) => {
        e.preventDefault();
        splitUploadArea.classList.remove('dragover');
        
        if (e.dataTransfer.files.length) {
            splitFileInput.files = e.dataTransfer.files;
            handleSplitFileSelect();
        }
    });
    
    splitMethod.addEventListener('change', function() {
        if (this.value === 'pages') {
            pageInput.style.display = 'block';
            rangeInput.style.display = 'none';
        } else {
            pageInput.style.display = 'none';
            rangeInput.style.display = 'block';
        }
    });
    
    splitBtn.addEventListener('click', splitPdf);
    
    // Join tab functionality
    const joinBrowseBtn = document.getElementById('joinBrowseBtn');
    const joinFileInput = document.getElementById('joinFileInput');
    const joinUploadArea = document.getElementById('joinUploadArea');
    const joinBtn = document.getElementById('joinBtn');
    const joinFileCount = document.getElementById('joinFileCount');
    
    joinBrowseBtn.addEventListener('click', () => {
        joinFileInput.click();
    });
    
    joinFileInput.addEventListener('change', function() {
        const fileCount = this.files.length;
        joinFileCount.textContent = fileCount;
        
        if (fileCount > 0) {
            document.getElementById('joinOptions').style.display = 'block';
        } else {
            document.getElementById('joinOptions').style.display = 'none';
        }
    });
    
    joinUploadArea.addEventListener('dragover', (e) => {
        e.preventDefault();
        joinUploadArea.classList.add('dragover');
    });
    
    joinUploadArea.addEventListener('dragleave', () => {
        joinUploadArea.classList.remove('dragover');
    });
    
    joinUploadArea.addEventListener('drop', (e) => {
        e.preventDefault();
        joinUploadArea.classList.remove('dragover');
        
        if (e.dataTransfer.files.length) {
            joinFileInput.files = e.dataTransfer.files;
            const fileCount = e.dataTransfer.files.length;
            joinFileCount.textContent = fileCount;
            
            if (fileCount > 0) {
                document.getElementById('joinOptions').style.display = 'block';
            }
        }
    });
    
    joinBtn.addEventListener('click', joinPdfs);
    
    function handleFileSelect() {
        if (fileInput.files.length > 0) {
            selectedFile = fileInput.files[0];
            
            if (selectedFile.type !== 'application/pdf') {
                alert('Please select a PDF file.');
                return;
            }
            
            // Display file info
            fileName.textContent = `File: ${selectedFile.name}`;
            fileSize.textContent = `Size: ${formatFileSize(selectedFile.size)}`;
            
            fileInfo.style.display = 'block';
            compressionOptions.style.display = 'block';
        }
    }
    
    function formatFileSize(bytes) {
        if (bytes === 0) return '0 Bytes';
        const k = 1024;
        const sizes = ['Bytes', 'KB', 'MB', 'GB'];
        const i = Math.floor(Math.log(bytes) / Math.log(k));
        return parseFloat((bytes / Math.pow(k, i)).toFixed(2)) + ' ' + sizes[i];
    }
    
    function compressFile() {
        if (!selectedFile) {
            alert('Please select a PDF file first.');
            return;
        }
        
        // Show progress section and hide other sections
        progressSection.style.display = 'block';
        compressionOptions.style.display = 'none';
        
        // Get selected compression level
        const compressionLevel = document.querySelector('input[name="compression"]:checked').value;
        
        // Create form data
        const formData = new FormData();
        formData.append('file', selectedFile);
        formData.append('compression', compressionLevel);
        
        // Send file to backend for compression
        const xhr = new XMLHttpRequest();
        
        // Update progress as upload progresses
        xhr.upload.addEventListener('progress', (e) => {
            if (e.lengthComputable) {
                const percentComplete = (e.loaded / e.total) * 100;
                updateProgress(percentComplete);
            }
        });
        
        xhr.addEventListener('load', () => {
            if (xhr.status === 200) {
                // Handle successful compression
                updateProgress(100);
                
                // Create blob from response
                const blob = new Blob([xhr.response], { type: 'application/pdf' });
                const url = window.URL.createObjectURL(blob);
                
                // Update download link
                downloadLink.href = url;
                downloadLink.download = `compressed_${selectedFile.name}`;
                
                // Calculate and show results
                setTimeout(() => {
                    showResults(selectedFile.size, blob.size);
                }, 500);
            } else {
                // Handle error
                alert('Error compressing PDF: ' + xhr.statusText);
                progressSection.style.display = 'none';
                compressionOptions.style.display = 'block';
            }
        });
        
        xhr.addEventListener('error', () => {
            alert('Network error occurred while compressing PDF');
            progressSection.style.display = 'none';
            compressionOptions.style.display = 'block';
        });
        
        // Send the request
        xhr.open('POST', '/compress', true);
        xhr.responseType = 'blob';  // Expect a blob response
        xhr.send(formData);
    }
    
    function updateProgress(percent) {
        progressFill.style.width = `${percent}%`;
        progressText.textContent = `${Math.floor(percent)}%`;
    }
    
    function showResults(originalSizeValue, compressedSizeValue) {
        // Hide progress section
        progressSection.style.display = 'none';
        
        // Calculate reduction
        const reductionValue = Math.floor(100 - (compressedSizeValue / originalSizeValue) * 100);
        
        // Update result section
        originalSize.textContent = formatFileSize(originalSizeValue);
        compressedSize.textContent = formatFileSize(compressedSizeValue);
        reduction.textContent = `${reductionValue}%`;
        
        // Show result section
        resultSection.style.display = 'block';
    }
    
    // Split PDF functionality
    function handleSplitFileSelect() {
        if (splitFileInput.files.length > 0) {
            const selectedFile = splitFileInput.files[0];
            
            if (selectedFile.type !== 'application/pdf') {
                alert('Please select a PDF file.');
                return;
            }
            
            // Show split options
            document.getElementById('splitOptions').style.display = 'block';
        }
    }
    
    function splitPdf() {
        const selectedFile = splitFileInput.files[0];
        if (!selectedFile) {
            alert('Please select a PDF file first.');
            return;
        }
        
        const splitMethodValue = splitMethod.value;
        let pageData = {};
        
        if (splitMethodValue === 'pages') {
            const pageNumbers = document.getElementById('pageNumbers').value;
            if (!pageNumbers.trim()) {
                alert('Please enter page numbers to split.');
                return;
            }
            pageData = { pages: pageNumbers };
        } else {
            const startPage = document.getElementById('startPage').value;
            const endPage = document.getElementById('endPage').value;
            
            if (!startPage || !endPage) {
                alert('Please enter both start and end pages.');
                return;
            }
            pageData = { start: startPage, end: endPage };
        }
        
        // Show progress section
        document.getElementById('progressSection').style.display = 'block';
        
        // Create form data
        const formData = new FormData();
        formData.append('file', selectedFile);
        formData.append('split_method', splitMethodValue);
        formData.append('page_data', JSON.stringify(pageData));
        
        // Send file to backend for splitting
        const xhr = new XMLHttpRequest();
        
        // Update progress as upload progresses
        xhr.upload.addEventListener('progress', (e) => {
            if (e.lengthComputable) {
                const percentComplete = (e.loaded / e.total) * 100;
                updateProgress(percentComplete);
            }
        });
        
        xhr.addEventListener('load', () => {
            if (xhr.status === 200) {
                // Handle successful split
                updateProgress(100);
                
                // Create blob from response
                const blob = new Blob([xhr.response], { type: 'application/zip' });
                const url = window.URL.createObjectURL(blob);
                
                // Update download link
                const downloadLink = document.createElement('a');
                downloadLink.href = url;
                downloadLink.download = `split_${selectedFile.name.replace('.pdf', '')}.zip`;
                downloadLink.click(); // Automatically trigger download
                
                // Calculate and show results
                setTimeout(() => {
                    document.getElementById('progressSection').style.display = 'none';
                    
                    // Show success message
                    const resultSection = document.getElementById('resultSection');
                    resultSection.innerHTML = '<h3>PDF Split Successfully!</h3><p>Split PDFs have been downloaded as a ZIP file.</p>';
                    resultSection.style.display = 'block';
                }, 500);
            } else {
                // Handle error
                alert('Error splitting PDF: ' + xhr.statusText);
                document.getElementById('progressSection').style.display = 'none';
            }
        });
        
        xhr.addEventListener('error', () => {
            alert('Network error occurred while splitting PDF');
            document.getElementById('progressSection').style.display = 'none';
        });
        
        // Send the request
        xhr.open('POST', '/split', true);
        xhr.responseType = 'blob';  // Expect a blob response
        xhr.send(formData);
    }
    
    // Join PDFs functionality
    function joinPdfs() {
        const files = joinFileInput.files;
        if (files.length < 2) {
            alert('Please select at least 2 PDF files to join.');
            return;
        }
        
        // Check if all files are PDFs
        for (let i = 0; i < files.length; i++) {
            if (files[i].type !== 'application/pdf') {
                alert('All files must be PDF files.');
                return;
            }
        }
        
        // Show progress section
        document.getElementById('progressSection').style.display = 'block';
        
        // Create form data
        const formData = new FormData();
        for (let i = 0; i < files.length; i++) {
            formData.append('files', files[i]);
        }
        
        // Send files to backend for joining
        const xhr = new XMLHttpRequest();
        
        // Update progress as upload progresses
        xhr.upload.addEventListener('progress', (e) => {
            if (e.lengthComputable) {
                const percentComplete = (e.loaded / e.total) * 100;
                updateProgress(percentComplete);
            }
        });
        
        xhr.addEventListener('load', () => {
            if (xhr.status === 200) {
                // Handle successful join
                updateProgress(100);
                
                // Create blob from response
                const blob = new Blob([xhr.response], { type: 'application/pdf' });
                const url = window.URL.createObjectURL(blob);
                
                // Update download link
                const downloadLink = document.createElement('a');
                downloadLink.href = url;
                downloadLink.download = `joined_pdfs.pdf`;
                downloadLink.click(); // Automatically trigger download
                
                // Calculate and show results
                setTimeout(() => {
                    document.getElementById('progressSection').style.display = 'none';
                    
                    // Show success message
                    const resultSection = document.getElementById('resultSection');
                    resultSection.innerHTML = '<h3>PDFs Joined Successfully!</h3><p>The joined PDF has been downloaded.</p>';
                    resultSection.style.display = 'block';
                }, 500);
            } else {
                // Handle error
                alert('Error joining PDFs: ' + xhr.statusText);
                document.getElementById('progressSection').style.display = 'none';
            }
        });
        
        xhr.addEventListener('error', () => {
            alert('Network error occurred while joining PDFs');
            document.getElementById('progressSection').style.display = 'none';
        });
        
        // Send the request
        xhr.open('POST', '/join', true);
        xhr.responseType = 'blob';  // Expect a blob response
        xhr.send(formData);
    }
});