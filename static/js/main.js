document.addEventListener('DOMContentLoaded', () => {
    const dropZone = document.getElementById('drop-zone');
    const fileInput = document.getElementById('file-input');
    const browseBtn = document.getElementById('browse-btn');
    const uploadForm = document.getElementById('upload-form');
    
    const uploadContent = document.getElementById('upload-content');
    const previewContainer = document.getElementById('preview-container');
    const imagePreview = document.getElementById('image-preview');
    const changeImgBtn = document.getElementById('change-img-btn');
    
    const loadingState = document.getElementById('loading-state');
    const resultsSection = document.getElementById('results-section');
    const newScanBtn = document.getElementById('new-scan-btn');
    
    // Drag & Drop Handlers
    ['dragenter', 'dragover', 'dragleave', 'drop'].forEach(eventName => {
        dropZone.addEventListener(eventName, preventDefaults, false);
    });
    
    function preventDefaults(e) {
        e.preventDefault();
        e.stopPropagation();
    }
    
    ['dragenter', 'dragover'].forEach(eventName => {
        dropZone.addEventListener(eventName, () => {
            dropZone.classList.add('drag-over');
        }, false);
    });
    
    ['dragleave', 'drop'].forEach(eventName => {
        dropZone.addEventListener(eventName, () => {
            dropZone.classList.remove('drag-over');
        }, false);
    });
    
    dropZone.addEventListener('drop', (e) => {
        const dt = e.dataTransfer;
        const files = dt.files;
        handleFiles(files);
    });
    
    browseBtn.addEventListener('click', () => {
        fileInput.click();
    });
    
    fileInput.addEventListener('change', function() {
        handleFiles(this.files);
    });
    
    function handleFiles(files) {
        if (files.length === 0) return;
        
        const file = files[0];
        
        // Validate file type
        if (!file.type.match('image.*')) {
            alert('Please select an image file (JPG/PNG).');
            return;
        }
        
        // Setup file reader for preview
        const reader = new FileReader();
        reader.readAsDataURL(file);
        
        reader.onloadend = function() {
            // Update UI
            imagePreview.src = reader.result;
            uploadContent.classList.add('hidden');
            previewContainer.classList.remove('hidden');
            
            // Re-assign file to input if it came from drag-drop
            if (fileInput.files.length === 0) {
                const dataTransfer = new DataTransfer();
                dataTransfer.items.add(file);
                fileInput.files = dataTransfer.files;
            }
        }
    }
    
    changeImgBtn.addEventListener('click', () => {
        fileInput.value = '';
        uploadContent.classList.remove('hidden');
        previewContainer.classList.add('hidden');
    });
    
    // Form Submission
    uploadForm.addEventListener('submit', async (e) => {
        e.preventDefault();
        
        const file = fileInput.files[0];
        if (!file) return;
        
        // UI Updates
        dropZone.classList.add('hidden');
        loadingState.classList.remove('hidden');
        resultsSection.classList.add('hidden');
        
        const formData = new FormData();
        formData.append('file', file);
        
        try {
            const response = await fetch('/predict', {
                method: 'POST',
                body: formData
            });
            
            const data = await response.json();
            
            if (data.error) {
                throw new Error(data.error);
            }
            
            displayResults(data);
            
        } catch (error) {
            console.error('Error:', error);
            alert('An error occurred during analysis: ' + error.message);
            // Reset UI
            dropZone.classList.remove('hidden');
            loadingState.classList.add('hidden');
        }
    });
    
    function displayResults(data) {
        // Hide loader, show results
        loadingState.classList.add('hidden');
        resultsSection.classList.remove('hidden');
        
        // Populate Diagnosis
        document.getElementById('pred-disease').textContent = data.prediction;
        document.getElementById('pred-confidence').textContent = (data.confidence * 100).toFixed(1);
        document.getElementById('pred-desc').textContent = data.description;
        
        // Populate Measures
        const measuresList = document.getElementById('measures-list');
        measuresList.innerHTML = '';
        
        data.preventive_measures.forEach(measure => {
            const li = document.createElement('li');
            li.textContent = measure;
            measuresList.appendChild(li);
        });
        
        // Scroll to results
        resultsSection.scrollIntoView({ behavior: 'smooth', block: 'start' });
    }
    
    // Reset Flow
    newScanBtn.addEventListener('click', () => {
        resultsSection.classList.add('hidden');
        fileInput.value = '';
        uploadContent.classList.remove('hidden');
        previewContainer.classList.add('hidden');
        dropZone.classList.remove('hidden');
        
        // Scroll to top
        window.scrollTo({ top: 0, behavior: 'smooth' });
    });
});
