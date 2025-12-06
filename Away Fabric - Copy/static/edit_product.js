// Select the required elements
const addImageBtn = document.getElementById('addImageBtn');
const imageList = document.getElementById('imageList');
const imageInput = document.getElementById('imageInput');

const addColorBtn = document.getElementById('addColorBtn');
const colorList = document.getElementById('colorList');

const addSizeBtn = document.getElementById('addSizeBtn');
const sizeList = document.getElementById('sizeList');

const addKeywordsBtn = document.getElementById('addKeywordsBtn');
const keywordsList = document.getElementById('keywordsList');

// Handle dynamic image input
addImageBtn.addEventListener('click', () => {
    imageInput.click();
});

imageInput.addEventListener('change', function () {
    const files = Array.from(this.files);
    files.forEach(file => {
        const imageContainer = document.createElement('div');
        imageContainer.className = 'image-item';

        const img = document.createElement('img');
        img.src = URL.createObjectURL(file);
        img.alt = 'Product Image';
        img.className = 'product-image';

        const removeBtn = document.createElement('button');
        removeBtn.textContent = 'Remove';
        removeBtn.type = 'button';
        removeBtn.className = 'remove-image-btn';

        removeBtn.addEventListener('click', () => {
            imageContainer.remove();
        });

        imageContainer.appendChild(img);
        imageContainer.appendChild(removeBtn);
        imageList.appendChild(imageContainer);
    });
});

// Handle dynamic color input
addColorBtn.addEventListener('click', () => {
    const colorInputWrapper = document.createElement('div');
    colorInputWrapper.className = 'color-input-wrapper';

    const colorInput = document.createElement('input');
    colorInput.type = 'text';
    colorInput.name = 'colors[]';
    colorInput.placeholder = 'Enter color';

    const removeButton = document.createElement('button');
    removeButton.textContent = 'Remove';
    removeButton.type = 'button';
    removeButton.className = 'remove-color-btn';

    removeButton.addEventListener('click', () => {
        colorInputWrapper.remove();
    });

    colorInputWrapper.appendChild(colorInput);
    colorInputWrapper.appendChild(removeButton);
    colorList.appendChild(colorInputWrapper);
});

// Handle dynamic size input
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
        sizeInputWrapper.remove();
    });

    sizeInputWrapper.appendChild(sizeInput);
    sizeInputWrapper.appendChild(removeButton);
    sizeList.appendChild(sizeInputWrapper);
});

// Handle dynamic keywords input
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
        keywordsInputWrapper.remove();
    });

    keywordsInputWrapper.appendChild(keywordsInput);
    keywordsInputWrapper.appendChild(removeButton);
    keywordsList.appendChild(keywordsInputWrapper);
});
