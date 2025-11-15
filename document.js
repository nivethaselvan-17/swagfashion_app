document.addEventListener('DOMContentLoaded', () => {
    const userImageUpload = document.getElementById('user-image-upload');
    const userImg = document.getElementById('user-img');
    const dressOptions = document.getElementById('dress-options');
    const tryOnImg = document.getElementById('try-on-img');

    // Load dress options (simulated) - replace with actual data from backend
    const dresses = [
        { id: 1, name: 'Red Dress', imageUrl: 'dress1.jpg' }, // Replace with actual image URLs
        { id: 2, name: 'Blue Dress', imageUrl: 'dress2.jpg' },
        { id: 3, name: 'Green Dress', imageUrl: 'dress3.jpg' }
    ];

    function loadDressOptions() {
        dresses.forEach(dress => {
            const dressDiv = document.createElement('div');
            dressDiv.innerHTML = `<img src="${dress.imageUrl}" alt="${dress.name}" width="100"><br><button data-dress-id="${dress.id}">Try On</button>`;
            dressOptions.appendChild(dressDiv);
        });
    }

    loadDressOptions();

    // Handle user image upload
    userImageUpload.addEventListener('change', (event) => {
        const file = event.target.files[0];
        if (file) {
            const reader = new FileReader();
            reader.onload = (e) => {
                userImg.src = e.target.result;
            };
            reader.readAsDataURL(file);
        }
    });

    // Handle dress selection (Try On button)
    dressOptions.addEventListener('click', (event) => {
        if (event.target.tagName === 'BUTTON') {
            const dressId = event.target.dataset.dressId;

            // Simulate "try-on" request to the backend
            // In a real application, you would send the user image and dress ID to the backend
            // and receive a processed image back.  This is a placeholder.
            tryOnImg.src = `dress${dressId}.jpg`; //just showing dress image instead of actual processing
            alert(`Trying on dress with ID: ${dressId} (Simulated)`);

            // ******** IMPORTANT *********
            // Here's where you would make an API call to your backend to process the image.
            // Example (using fetch API):
            /*
            fetch('/try_on', {
                method: 'POST',
                body: JSON.stringify({
                    userImage: userImg.src,
                    dressId: dressId
                }),
                headers: {
                    'Content-Type': 'application/json'
                }
            })
            .then(response => response.json())
            .then(data => {
                tryOnImg.src = data.resultImage; // Backend sends back the processed image URL
            })
            .catch(error => {
                console.error('Error:', error);
                alert('Error processing image.');
            });
            */
        }
    });
});
