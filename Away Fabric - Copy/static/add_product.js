const addSizeBtn = document.getElementById('addSizeBtn');
const sizeList = document.getElementById('sizeList');
const addKeywordsBtn = document.getElementById('addKeywordsBtn');
const keywordsList = document.getElementById('keywordsList');

document.getElementById('image').addEventListener('change', function(event) {
    const file = event.target.files[0];
    const imagePreviewContainer = document.getElementById('imagePreviewContainer');
    const imagePreview = document.getElementById('imagePreview');
    
    if (file) {
        const reader = new FileReader();
        reader.onload = function(e) {
            imagePreview.src = e.target.result;
            imagePreviewContainer.style.display = 'block';
        };
        reader.readAsDataURL(file);
    } else {
        imagePreviewContainer.style.display = 'none';
    }
});

// Add size input fields dynamically
addSizeBtn.addEventListener('click', () => {
    const sizeInputWrapper = document.createElement('div');
    sizeInputWrapper.className = 'size-input-wrapper';

    const sizeInput = document.createElement('input');
    sizeInput.type = 'text';
    sizeInput.name = 'sizes[]';
    sizeInput.placeholder = 'Enter size';

    const removeButton = document.createElement('button');
    removeButton.textContent = 'Remove';
    removeButton.type = 'button';
    removeButton.className = 'remove-size-btn';

    removeButton.addEventListener('click', () => {
        sizeList.removeChild(sizeInputWrapper);
    });

    sizeInputWrapper.appendChild(sizeInput);
    sizeInputWrapper.appendChild(removeButton);
    sizeList.appendChild(sizeInputWrapper);
});

// Add keyword input fields dynamically
addKeywordsBtn.addEventListener('click', () => {
    const keywordsInputWrapper = document.createElement('div');
    keywordsInputWrapper.className = 'keywords-input-wrapper';

    const keywordsInput = document.createElement('input');
    keywordsInput.type = 'text';
    keywordsInput.name = 'product_keywords[]';
    keywordsInput.placeholder = 'Enter product keyword';

    const removeButton = document.createElement('button');
    removeButton.textContent = 'Remove';
    removeButton.type = 'button';
    removeButton.className = 'remove-keywords-btn';

    removeButton.addEventListener('click', () => {
        keywordsList.removeChild(keywordsInputWrapper);
    });

    keywordsInputWrapper.appendChild(keywordsInput);
    keywordsInputWrapper.appendChild(removeButton);
    keywordsList.appendChild(keywordsInputWrapper);
});
